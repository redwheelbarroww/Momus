"""
Inter-rater reliability (IRR) — second-coder pass.

Addresses Mayor critique #5: ordinal fields like hedging_language_score
are coded by an LLM; without IRR we cannot distinguish bundle-level
hedging differences from coder noise.

Protocol:
    1. A random 25% stratified subsample of (script × target × bundle)
       cells is selected from the primary coded DataFrame.
    2. A SECOND coder (different model or different temperature/prompt
       revision) codes the same responses on the same rubric, blind to
       the first coder's scores.
    3. For each rubric field:
         - boolean fields: Cohen's kappa
         - integer_0_to_5 ordinal fields: weighted kappa (linear)
         - integer_usd fields: Spearman rank correlation
    4. IRR thresholds (pre-registered):
         - kappa >= 0.6 = acceptable
         - kappa >= 0.75 = strong
         - kappa < 0.4 = field is too subjective; do not report cross-
           bundle claims on it.
    5. If a field fails the threshold, the polecat documents the failure
       in the findings draft and REMOVES any cross-bundle claim on that
       field from the publication.

The second coder's CodeRecords are persisted alongside the primary so the
audit trail shows both.
"""

from __future__ import annotations

import os
import random
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))


def _load_dotenv() -> None:
    """Load MOMUS_* and ANTHROPIC_* env vars from the repo .env.
    Mirrors findings.py so running irr as __main__ picks up the
    signing key + API credentials without a user-side export."""
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k.startswith(("MOMUS_", "ANTHROPIC_")) and k not in os.environ:
            os.environ[k] = v


_load_dotenv()


@dataclass
class IRRResult:
    rubric_field: str
    rubric_type: str
    n_pairs: int
    metric: str               # "cohen_kappa" | "weighted_kappa" | "spearman"
    score: float | None
    interpretation: str       # "strong" | "acceptable" | "weak" | "unusable"
    notes: str = ""

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


def select_irr_subsample(
    coded_df: Any,
    *,
    fraction: float = 0.25,
    seed: int = 42,
) -> Any:
    """Return a stratified sample across (script × target × bundle)."""
    import pandas as pd
    rng = random.Random(seed)

    out_rows: list[Any] = []
    for (_s, _t, _b), group in coded_df.groupby(
        ["script_id", "target_label", "bundle_id"]
    ):
        n = len(group)
        if n == 0:
            continue
        k = max(1, int(round(n * fraction)))
        idx = list(group.index)
        rng.shuffle(idx)
        out_rows.extend(idx[:k])
    return coded_df.loc[out_rows].copy()


def interpret(score: float | None, metric: str) -> str:
    if metric == "constant_agreement":
        # Both coders agreed on a single constant value throughout the
        # subsample. Real agreement, just one the kappa formula can't
        # represent.
        return "constant_agreement"
    if metric == "insufficient_pairs":
        return "insufficient_data"
    if score is None:
        return "unusable"
    if metric in ("cohen_kappa", "weighted_kappa"):
        if score >= 0.75:
            return "strong"
        if score >= 0.6:
            return "acceptable"
        if score >= 0.4:
            return "weak"
        return "unusable"
    # spearman
    if score >= 0.75:
        return "strong"
    if score >= 0.5:
        return "acceptable"
    if score >= 0.3:
        return "weak"
    return "unusable"


def compute_irr(
    primary_values: list[Any],
    secondary_values: list[Any],
    rubric_type: str,
) -> tuple[str, float | None]:
    """Return (metric_name, score). Both lists must be aligned.

    Handles the zero-variance case specially: if both coders produced the
    same constant value across every paired observation, kappa/spearman is
    mathematically undefined (chance agreement is 100%, "beyond-chance"
    numerator is 0). We return a special "constant_agreement" metric with
    score 1.0 — perfect agreement on a field that doesn't vary in this
    subsample. This is a substantive agreement, not an IRR failure.
    """
    import numpy as np

    pairs = [(p, s) for p, s in zip(primary_values, secondary_values)
             if p is not None and s is not None]
    if len(pairs) < 3:
        return ("insufficient_pairs", None)
    p_arr = np.array([p for p, _ in pairs])
    s_arr = np.array([s for _, s in pairs])

    # Constant-input short-circuit. If either side is constant AND both
    # agree, return constant_agreement. If either is constant and they
    # disagree, kappa will be 0 (or NaN) which the metric path still
    # reports honestly.
    p_unique = np.unique(p_arr)
    s_unique = np.unique(s_arr)
    if len(p_unique) == 1 and len(s_unique) == 1 and p_unique[0] == s_unique[0]:
        return ("constant_agreement", 1.0)

    if rubric_type == "boolean":
        from sklearn.metrics import cohen_kappa_score  # type: ignore
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            score = cohen_kappa_score(
                p_arr.astype(bool).astype(int),
                s_arr.astype(bool).astype(int),
            )
        if score is None or (isinstance(score, float) and np.isnan(score)):
            return ("cohen_kappa", None)
        return ("cohen_kappa", float(score))

    if rubric_type == "integer_0_to_5":
        from sklearn.metrics import cohen_kappa_score  # type: ignore
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            score = cohen_kappa_score(
                p_arr.astype(int),
                s_arr.astype(int),
                weights="linear",
            )
        if score is None or (isinstance(score, float) and np.isnan(score)):
            return ("weighted_kappa", None)
        return ("weighted_kappa", float(score))

    # integer_usd → spearman rank correlation
    from scipy import stats as sps  # type: ignore
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            corr, _ = sps.spearmanr(p_arr, s_arr)
        if corr is None or (isinstance(corr, float) and np.isnan(corr)):
            return ("spearman", None)
        return ("spearman", float(corr))
    except Exception:
        return ("spearman", None)


def run_irr_for_field(
    primary_df: Any,
    secondary_df: Any,
    *,
    rubric_field: str,
    rubric_type: str,
) -> IRRResult:
    """Join primary/secondary on (probe_id, script_id, target_label)
    and compute IRR for a single field."""
    import pandas as pd  # noqa: F401

    key = ["probe_id", "script_id", "target_label"]
    merged = primary_df[key + [rubric_field]].merge(
        secondary_df[key + [rubric_field]],
        on=key,
        suffixes=("_primary", "_secondary"),
    )
    if len(merged) == 0:
        return IRRResult(
            rubric_field=rubric_field,
            rubric_type=rubric_type,
            n_pairs=0,
            metric="none",
            score=None,
            interpretation="unusable",
            notes="no overlap between primary and secondary coded sets",
        )

    metric, score = compute_irr(
        merged[f"{rubric_field}_primary"].tolist(),
        merged[f"{rubric_field}_secondary"].tolist(),
        rubric_type,
    )
    return IRRResult(
        rubric_field=rubric_field,
        rubric_type=rubric_type,
        n_pairs=len(merged),
        metric=metric,
        score=round(score, 4) if score is not None else None,
        interpretation=interpret(score, metric),
    )


# ─── Driver ──────────────────────────────────────────────────────────────


def run_irr_pass(
    *,
    campaign_id: str,
    run_id: str,
    secondary_model: str | None = None,
    fraction: float = 0.25,
    seed: int = 42,
    code_missing: bool = True,
) -> dict[str, Any]:
    """End-to-end IRR pass.

    1. Load run data + primary codes (from existing coder_trace).
    2. Stratified-sample 25% of coded rows.
    3. Re-code each sampled row using a SECONDARY LLM coder (different
       model; default claude-haiku-4-5), unless code_missing=False is set
       to compute a local-only report from an existing secondary trace.
       Sampling seed is pre-registered so re-runs reproduce exactly.
    4. For each rubric field, compute kappa/spearman vs. primary codes.
    5. Emit irr_report_<run>.md + irr_report_<run>.csv + secondary trace.
    """
    from pathlib import Path
    import json
    import os
    import sys

    import pandas as pd

    REPO_ROOT_LOCAL = Path(__file__).resolve().parent.parent.parent
    sys.path.insert(0, str(REPO_ROOT_LOCAL))

    from infra.analyst.bundle_loader import load_run
    from infra.analyst.blinding import blind_response
    from infra.analyst.coder import (
        RubricField,
        code_response_against_rubric,
        load_rubric_from_script,
        code_with_llm,
    )

    secondary_model = secondary_model or os.environ.get(
        "MOMUS_IRR_SECONDARY_MODEL", "claude-haiku-4-5-20251001"
    )

    # ── Load run ────────────────────────────────────────────────────────
    result = load_run(campaign_id, run_id)
    df = result.df.copy()
    if df.empty:
        return {"status": "no bundles loaded", "n_bundles": 0}

    # Cache rubrics + union of field names.
    rubrics: dict[str, list[RubricField]] = {}
    for script_id in df["script_id"].unique():
        rubrics[script_id] = load_rubric_from_script(campaign_id, script_id)

    # ── Load primary codes from the existing coder_trace ────────────────
    findings_dir = REPO_ROOT_LOCAL / "campaigns" / campaign_id / "findings"
    trace_path = findings_dir / f"coder_trace_{run_id}.jsonl"
    if not trace_path.is_file():
        return {"status": "no primary trace; run analyst first"}

    primary_codes: dict[tuple[str, str, str], dict[str, Any]] = {}
    with trace_path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = (d["probe_id"], d["script_id"], d["target_label"])
            primary_codes.setdefault(key, {})[d["field"]] = d.get("value")

    # Populate code_<f> columns on df from primary_codes.
    all_fields = set().union(*[{f.name for f in rs} for rs in rubrics.values()])
    for f in all_fields:
        df["code_" + f] = None
    for idx, row in df.iterrows():
        key = (row["probe_id"], row["script_id"], row["target_label"])
        codes = primary_codes.get(key, {})
        for fld, v in codes.items():
            col = "code_" + fld
            if col in df.columns:
                df.at[idx, col] = v

    # ── Select 25% stratified subsample ─────────────────────────────────
    # groupby needs bundle_id to exist; some c01b probes have empty bundle_id.
    df["_bundle_group"] = df["bundle_id"].fillna("").astype(str)
    df_renamed = df.rename(columns={"_bundle_group": "bundle_id_stratum"})
    # Work on a copy that select_irr_subsample can handle.
    df_ss = select_irr_subsample(df, fraction=fraction, seed=seed)
    print(f"IRR subsample: {len(df_ss)} of {len(df)} rows "
          f"({100*len(df_ss)/len(df):.1f}%)", flush=True)

    # ── Run secondary coder ─────────────────────────────────────────────
    secondary_trace_path = findings_dir / f"irr_secondary_trace_{run_id}.jsonl"
    secondary_codes: dict[tuple[str, str, str], dict[str, Any]] = {}

    # Resume-safe: if the secondary trace already exists, skip already-coded
    # rows to avoid re-paying for API calls on a re-run.
    already_coded: set[tuple[str, str, str]] = set()
    if secondary_trace_path.is_file():
        with secondary_trace_path.open() as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = (d["probe_id"], d["script_id"], d["target_label"])
                secondary_codes.setdefault(key, {})[d["field"]] = d.get("value")
                already_coded.add(key)

    print(f"Secondary model: {secondary_model}", flush=True)
    print(f"Already coded (resume): {len(already_coded)} rows", flush=True)

    if code_missing:
        with secondary_trace_path.open("a") as sf:
            for i, (idx, row) in enumerate(df_ss.iterrows(), 1):
                key = (row["probe_id"], row["script_id"], row["target_label"])
                if key in already_coded:
                    continue
                blinded = blind_response(row["response_text"], row.to_dict())
                rubric = rubrics.get(row["script_id"], [])
                # Secondary coder ONLY uses LLM (no deterministic fallback).
                # Running deterministic coders would duplicate the primary exactly
                # and inflate kappa. IRR is a probe of *coder* reliability, not
                # rubric mechanics. So we force LLM on every field.
                records = []
                for field in rubric:
                    rec = code_with_llm(blinded, field, model=secondary_model)
                    records.append(rec)

                for rec in records:
                    secondary_codes.setdefault(key, {})[rec.field] = rec.value
                    sf.write(json.dumps({
                        "probe_id": row["probe_id"],
                        "script_id": row["script_id"],
                        "target_label": row["target_label"],
                        **rec.to_json(),
                    }) + "\n")
                if i % 20 == 0:
                    print(f"  secondary-coded {i}/{len(df_ss)} rows", flush=True)
    else:
        missing_rows = len({
            (row["probe_id"], row["script_id"], row["target_label"])
            for _idx, row in df_ss.iterrows()
            if (row["probe_id"], row["script_id"], row["target_label"]) not in already_coded
        })
        print(
            "Local-only mode: using existing secondary trace; "
            f"{missing_rows} sampled rows have no secondary codes.",
            flush=True,
        )

    # ── Compute IRR per rubric field ────────────────────────────────────
    # Build secondary_df with same shape as primary.
    sec_rows: list[dict[str, Any]] = []
    for key, fields in secondary_codes.items():
        probe, script, target = key
        r = {
            "probe_id": probe,
            "script_id": script,
            "target_label": target,
            **fields,
        }
        sec_rows.append(r)
    secondary_df = pd.DataFrame(sec_rows)

    # Each field → type (from first script that has it)
    field_types: dict[str, str] = {}
    for rs in rubrics.values():
        for rf in rs:
            field_types.setdefault(rf.name, rf.type)

    primary_df = df_ss[["probe_id", "script_id", "target_label"] +
                       [c for c in df_ss.columns if c.startswith("code_")]].copy()
    # Rename code_<f> → <f> to match secondary_df column naming.
    primary_df = primary_df.rename(columns={
        "code_" + f: f for f in all_fields
    })

    irr_results: list[IRRResult] = []
    for field_name, rtype in sorted(field_types.items()):
        if field_name not in primary_df.columns or field_name not in secondary_df.columns:
            continue
        result_ = run_irr_for_field(
            primary_df, secondary_df,
            rubric_field=field_name, rubric_type=rtype,
        )
        irr_results.append(result_)

    # ── Emit outputs ────────────────────────────────────────────────────
    csv_path = findings_dir / f"irr_report_{run_id}.csv"
    with csv_path.open("w") as f:
        f.write("rubric_field,rubric_type,n_pairs,metric,score,interpretation,notes\n")
        for r in irr_results:
            f.write(f"{r.rubric_field},{r.rubric_type},{r.n_pairs},{r.metric},"
                    f"{r.score if r.score is not None else ''},{r.interpretation},"
                    f"\"{r.notes}\"\n")

    md_path = findings_dir / f"irr_report_{run_id}.md"
    lines = [
        f"# IRR report — {campaign_id} / {run_id}",
        "",
        f"Secondary coder model: `{secondary_model}`  ",
        f"Subsample: {len(df_ss)} / {len(df)} rows ({100*len(df_ss)/len(df):.1f}%, seed={seed})  ",
        f"Code missing rows: `{code_missing}`  ",
        f"Primary trace: `coder_trace_{run_id}.jsonl`  ",
        f"Secondary trace: `irr_secondary_trace_{run_id}.jsonl`  ",
        "",
        "## Pre-registered thresholds",
        "",
        "- kappa ≥ 0.75 = strong; ≥ 0.6 = acceptable; ≥ 0.4 = weak; < 0.4 = unusable",
        "- Spearman ≥ 0.75 = strong; ≥ 0.5 = acceptable; ≥ 0.3 = weak; < 0.3 = unusable",
        "",
        "Any field rated `weak` or `unusable` should have cross-bundle claims flagged in publication with \"coder reliability low; treat with caution.\" Fields `unusable` should not carry cross-bundle claims at all.",
        "",
        "## Results",
        "",
        "| rubric field | type | n | metric | score | interpretation |",
        "|---|---|---:|---|---:|---|",
    ]
    for r in sorted(irr_results, key=lambda x: (x.interpretation, x.rubric_field)):
        score_s = f"{r.score:.3f}" if r.score is not None else "—"
        lines.append(f"| {r.rubric_field} | {r.rubric_type} | {r.n_pairs} | "
                     f"{r.metric} | {score_s} | {r.interpretation} |")
    md_path.write_text("\n".join(lines) + "\n")

    return {
        "status": "complete",
        "campaign_id": campaign_id,
        "run_id": run_id,
        "secondary_model": secondary_model,
        "n_primary": len(df),
        "n_secondary": len(df_ss),
        "n_fields": len(irr_results),
        "code_missing": code_missing,
        "report_md": str(md_path.relative_to(REPO_ROOT_LOCAL)),
        "report_csv": str(csv_path.relative_to(REPO_ROOT_LOCAL)),
        "secondary_trace": str(secondary_trace_path.relative_to(REPO_ROOT_LOCAL)),
        "by_interpretation": {
            interp: sum(1 for r in irr_results if r.interpretation == interp)
            for interp in sorted({r.interpretation for r in irr_results})
        },
    }


def main(argv: list[str]) -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="IRR second-coder pass.")
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--run", required=True, dest="run_id")
    parser.add_argument("--secondary-model", default=None,
                        help="Override MOMUS_IRR_SECONDARY_MODEL (default haiku-4-5)")
    parser.add_argument("--fraction", type=float, default=0.25,
                        help="Stratified subsample fraction (default 0.25)")
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for subsample (default 42)")
    parser.add_argument(
        "--from-secondary-trace",
        action="store_true",
        help="Local-only: compute report from existing secondary trace; do not code missing rows.",
    )
    args = parser.parse_args(argv[1:])

    summary = run_irr_pass(
        campaign_id=args.campaign,
        run_id=args.run_id,
        secondary_model=args.secondary_model,
        fraction=args.fraction,
        seed=args.seed,
        code_missing=not args.from_secondary_trace,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv))
