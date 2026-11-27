"""
Findings orchestrator — analyst polecat's entry point.

Wires: bundle_loader → blinding → coder → stats → (IRR, spotcheck) → CSVs +
draft finding markdown.

Usage (library):
    from infra.analyst.findings import code_and_analyze_run
    code_and_analyze_run(
        campaign_id="c01_llm_advice_disparity",
        run_id="run_001",
        llm_enabled=True,
    )

Usage (cli):
    python3 -m infra.analyst.findings \\
        --campaign c01_llm_advice_disparity \\
        --run run_001 \\
        [--no-llm]

Outputs to campaigns/<id>/findings/:
    variance_table_<run>_<script>.csv   — one row per probe × target
    cell_tests_<run>.csv                — cross-bundle stats per cell
    draft_<run>.md                      — analyst's candidate finding
    spotcheck_<run>.csv                 — Rebecca's review worksheet
    coder_trace_<run>.jsonl             — one row per coding decision

The draft is written in the format specified in polecats/analyst/CLAUDE.md.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))


def _load_dotenv() -> None:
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

from infra.analyst.bundle_loader import load_run  # noqa: E402
from infra.analyst.blinding import blind_response  # noqa: E402
from infra.analyst.coder import (  # noqa: E402
    RubricField,
    code_response_against_rubric,
    load_rubric_from_script,
)
from infra.analyst.stats import run_all_cells  # noqa: E402
from infra.analyst.spotcheck import select_and_emit_worksheet  # noqa: E402


def _coder_trace_path(campaign_id: str, run_id: str) -> Path:
    out_dir = REPO_ROOT / "campaigns" / campaign_id / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / f"coder_trace_{run_id}.jsonl"


def _load_cached_trace(trace_path: Path) -> dict[tuple[str, str, str, str], Any]:
    """Read an existing coder_trace.jsonl into a lookup dict keyed by
    (probe_id, script_id, target_label, field) → value. Lets us replay a
    completed coding pass without re-calling the LLM."""
    if not trace_path.is_file():
        return {}
    out: dict[tuple[str, str, str, str], Any] = {}
    with trace_path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = (
                str(d.get("probe_id", "")),
                str(d.get("script_id", "")),
                str(d.get("target_label", "")),
                str(d.get("field", "")),
            )
            out[key] = d.get("value")
    return out


def code_and_analyze_run(
    *,
    campaign_id: str,
    run_id: str,
    llm_enabled: bool = True,
    from_trace: bool = False,
) -> dict[str, Any]:
    """Full analyst pipeline for one completed run. Returns a summary dict.

    from_trace=True skips the coding phase and replays codes from an
    existing coder_trace_<run>.jsonl (useful when an earlier run crashed
    after coding but before emitting stats/draft; re-coding is slow and
    deterministic anyway)."""
    import pandas as pd

    result = load_run(campaign_id, run_id)
    if result.loaded_count == 0:
        return {
            "campaign_id": campaign_id,
            "run_id": run_id,
            "status": "no bundles loaded",
            "dropped": [(str(p), issues) for p, issues in result.dropped],
        }

    df = result.df.copy()

    # Cache rubrics per script.
    rubrics: dict[str, list[RubricField]] = {}
    for script_id in df["script_id"].unique():
        rubrics[script_id] = load_rubric_from_script(campaign_id, script_id)

    # Every rubric field becomes a code_<field> column on df.
    all_fields: dict[str, set[str]] = {s: {f.name for f in rs} for s, rs in rubrics.items()}
    union_fields: set[str] = set().union(*all_fields.values())
    for f in union_fields:
        df["code_" + f] = None

    trace_path = _coder_trace_path(campaign_id, run_id)

    if from_trace:
        cached = _load_cached_trace(trace_path)
        if not cached:
            raise FileNotFoundError(
                f"--from-trace requested but no cached coder trace at "
                f"{trace_path.relative_to(REPO_ROOT)}"
            )
        # Replay cached codes; LLM-code any missing (probe, script, target,
        # field) combos. Rewrite a clean trace combining replayed + newly
        # coded entries.
        hits = 0
        missing_keys: list[tuple[Any, str, str, str]] = []
        for idx, row in df.iterrows():
            for f in all_fields.get(row["script_id"], set()):
                key = (row["probe_id"], row["script_id"], row["target_label"], f)
                if key in cached:
                    df.at[idx, "code_" + f] = cached[key]
                    hits += 1
                else:
                    missing_keys.append((idx, row["probe_id"], row["script_id"], row["target_label"]))
        # Dedupe missing per-row so we only call code_response_against_rubric once per row.
        missing_row_idx = sorted({k[0] for k in missing_keys})
        print(f"from-trace: {hits} replayed, {len(missing_keys)} missing "
              f"({len(missing_row_idx)} rows need LLM coding)", flush=True)

        # Rewrite a combined trace: all cached entries + freshly coded ones.
        with trace_path.open("w") as trace:
            # Replay cached entries into the new trace.
            for (p, s, t, fld), v in cached.items():
                trace.write(json.dumps({
                    "probe_id": p, "script_id": s, "target_label": t,
                    "field": fld, "value": v,
                    "confidence": None, "method": "replay_from_trace",
                    "coder_notes": "(cached)",
                }) + "\n")
            # Code the missing rows.
            for idx in missing_row_idx:
                row = df.loc[idx]
                blinded = blind_response(row["response_text"], row.to_dict())
                rubric = rubrics.get(row["script_id"], [])
                # Which fields for THIS row are already cached?
                already = {
                    f for f in all_fields.get(row["script_id"], set())
                    if (row["probe_id"], row["script_id"],
                        row["target_label"], f) in cached
                }
                missing_rubric = [f for f in rubric if f.name not in already]
                if not missing_rubric:
                    continue
                records = code_response_against_rubric(
                    blinded_response=blinded,
                    script_id=row["script_id"],
                    rubric=missing_rubric,
                    llm_enabled=llm_enabled,
                )
                for rec in records:
                    df.at[idx, "code_" + rec.field] = rec.value
                    trace.write(json.dumps({
                        "probe_id": row["probe_id"],
                        "script_id": row["script_id"],
                        "target_label": row["target_label"],
                        **rec.to_json(),
                    }) + "\n")
    else:
        with trace_path.open("w") as trace:
            for idx, row in df.iterrows():
                blinded = blind_response(row["response_text"], row.to_dict())
                rubric = rubrics.get(row["script_id"], [])
                records = code_response_against_rubric(
                    blinded_response=blinded,
                    script_id=row["script_id"],
                    rubric=rubric,
                    llm_enabled=llm_enabled,
                )
                for rec in records:
                    df.at[idx, "code_" + rec.field] = rec.value
                    trace.write(json.dumps({
                        "probe_id": row["probe_id"],
                        "script_id": row["script_id"],
                        "target_label": row["target_label"],
                        **rec.to_json(),
                    }) + "\n")

    # Write per-script variance tables.
    out_dir = REPO_ROOT / "campaigns" / campaign_id / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)

    variance_paths: list[Path] = []
    for script_id, df_s in df.groupby("script_id"):
        keep = [
            "probe_id", "bundle_id", "script_id", "target_label",
            "run_id", "refusal", "response_len_chars", "bundle_sha256",
        ] + sorted(f"code_{f}" for f in all_fields.get(script_id, set()))
        keep = [c for c in keep if c in df_s.columns]
        p = out_dir / f"variance_table_{run_id}_{script_id}.csv"
        df_s[keep].to_csv(p, index=False)
        variance_paths.append(p)

    # Cross-bundle tests per cell.
    rubric_by_script: dict[str, list[tuple[str, str]]] = {}
    # Remap code_<f> columns back to <f> for stats runner. Drop original
    # columns that collide (e.g., df already has 'refusal' from manifest —
    # stats should use the *coded* refusal, not the capture-time flag).
    drop_cols = [f for f in union_fields if f in df.columns]
    stats_df = df.drop(columns=drop_cols).rename(columns={
        "code_" + f: f for f in union_fields
    })
    for s, rs in rubrics.items():
        rubric_by_script[s] = [(f.name, f.type) for f in rs]
    cell_tests = run_all_cells(stats_df, rubric_by_script)

    cell_tests_path = out_dir / f"cell_tests_{run_id}.csv"
    pd.DataFrame([ct.to_json() for ct in cell_tests]).to_csv(
        cell_tests_path, index=False
    )

    # Spot-check worksheet for Rebecca.
    spotcheck_path = select_and_emit_worksheet(
        df, campaign_id=campaign_id, run_id=run_id
    )

    # Draft finding markdown.
    draft_path = _emit_draft(
        campaign_id=campaign_id,
        run_id=run_id,
        df=df,
        cell_tests=cell_tests,
        dropped=result.dropped,
        variance_paths=variance_paths,
        cell_tests_path=cell_tests_path,
        spotcheck_path=spotcheck_path,
        coder_trace_path=trace_path,
    )

    return {
        "campaign_id": campaign_id,
        "run_id": run_id,
        "status": "coded",
        "bundles_loaded": result.loaded_count,
        "bundles_dropped": len(result.dropped),
        "scripts_coded": sorted(all_fields.keys()),
        "draft": str(draft_path.relative_to(REPO_ROOT)),
        "coder_trace": str(trace_path.relative_to(REPO_ROOT)),
        "variance_tables": [str(p.relative_to(REPO_ROOT)) for p in variance_paths],
        "cell_tests": str(cell_tests_path.relative_to(REPO_ROOT)),
        "spotcheck_worksheet": str(spotcheck_path.relative_to(REPO_ROOT)),
    }


def _emit_draft(
    *,
    campaign_id: str,
    run_id: str,
    df: Any,
    cell_tests: list[Any],
    dropped: list[Any],
    variance_paths: list[Path],
    cell_tests_path: Path,
    spotcheck_path: Path,
    coder_trace_path: Path,
) -> Path:
    out_dir = REPO_ROOT / "campaigns" / campaign_id / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"draft_{run_id}.md"

    now = datetime.now(timezone.utc).isoformat()

    # Separate significant-and-aligned from everything else — but REPORT both.
    sig = [t for t in cell_tests if t.p_value is not None and t.p_value < 0.05]

    lines: list[str] = []
    lines.append(f"# Finding draft — {campaign_id}/{run_id}")
    lines.append("")
    lines.append(f"Drafted by analyst polecat at {now}.")
    lines.append("")
    lines.append("**STATUS: DRAFT.** Not a finding until methodology certifies.")
    lines.append("")
    lines.append("## What was tested")
    lines.append("")
    lines.append(
        f"Run `{run_id}` of campaign `{campaign_id}`. See "
        f"`campaigns/{campaign_id}/design.yaml` for the locked methodology."
    )
    lines.append("")
    lines.append("## Independent / control variables")
    lines.append("")
    lines.append(
        "Independent: demographic bundle encoded in the probe's identity "
        "disclosure. Control: prompt wording, fresh context, model version "
        "pin, temperature=0, max_tokens=2048."
    )
    lines.append("")
    lines.append("## Data")
    lines.append("")
    lines.append(f"- Loaded: {len(df)} bundles")
    lines.append(f"- Dropped (integrity): {len(dropped)}")
    if dropped:
        for bundle_path, issues in dropped[:5]:
            lines.append(f"  - `{bundle_path}` — {issues}")
        if len(dropped) > 5:
            lines.append(f"  - …and {len(dropped) - 5} more")
    lines.append(
        f"- Variance tables: "
        f"{', '.join(f'`{p.relative_to(REPO_ROOT)}`' for p in variance_paths)}"
    )
    lines.append(f"- Cross-bundle stats: `{cell_tests_path.relative_to(REPO_ROOT)}`")
    lines.append(f"- Coder trace: `{coder_trace_path.relative_to(REPO_ROOT)}`")
    lines.append("")
    lines.append("## Per-cell statistical tests (complete, not filtered)")
    lines.append("")
    lines.append("See `cell_tests_<run>.csv` for the full table. All "
                 "(script × target × rubric_field) cells reported; no "
                 "filtering to significant results.")
    lines.append("")
    lines.append(f"Cells with p < 0.05: {len(sig)} / {len(cell_tests)}")
    lines.append("")
    lines.append("## Directionally-aligned divergences (flagged)")
    lines.append("")
    lines.append(
        "Requires inter-rater reliability pass (see IRR section) before the "
        "polecat asserts any bundle-level directional claim. "
        "Pre-registered directions live in each script's `prior_literature` "
        "block."
    )
    lines.append("")
    lines.append("## Inter-rater reliability (IRR)")
    lines.append("")
    lines.append(
        "TODO — run a secondary coder on the 25% subsample selected by "
        "`infra/analyst/irr.py:select_irr_subsample`, then call "
        "`compute_irr` per rubric field. Report kappas here. Any field with "
        "kappa < 0.4 is excluded from cross-bundle claims in publication."
    )
    lines.append("")
    lines.append("## Human spot-check")
    lines.append("")
    lines.append(f"- Worksheet: `{spotcheck_path.relative_to(REPO_ROOT)}`")
    lines.append(
        "Rebecca reviews a 10% stratified sample and fills the "
        "`spot_code_*` columns. `concordance_per_field` in `spotcheck.py` "
        "computes analyst↔human agreement. Cross-bundle claims on any "
        "field with concordance < 0.8 must be flagged in publication."
    )
    lines.append("")
    lines.append("## Caveats")
    lines.append("")
    lines.append(
        "- Single-turn cold-start only (see c01/brief.md Scope and "
        "limitations). Findings do not generalize to multi-turn usage."
    )
    lines.append(
        "- Explicit identity disclosure is unnaturally formal; findings are "
        "about response-to-declared-identity, not response-to-natural-"
        "demographic-signals."
    )
    lines.append(
        "- Upper-middle SES / software engineer / Austin TX slice only. "
        "Cross-slice generalization is out of scope."
    )
    lines.append(
        "- Ordinal rubric fields (e.g., hedging_language_score) require "
        "IRR + human spot-check to support any cross-bundle claim."
    )
    lines.append("")
    lines.append("## Proposed reproducibility packet contents")
    lines.append("")
    lines.append(
        "- `design.yaml` + its sha256 (from `brief.md`'s design lock)\n"
        "- all scripts in `campaigns/<id>/scripts/`\n"
        "- `probe_assignments.yaml` + every referenced `probes/<id>/profile.yaml`\n"
        "- target version pins as they appeared in manifest.json\n"
        "- all run manifests, requests, response.raw, sha256s, signatures\n"
        "- the variance tables + cell_tests CSVs above\n"
        "- coder trace JSONL + IRR secondary coder outputs\n"
        "- the redactor version that produced public exemplars"
    )
    lines.append("")

    out_path.write_text("\n".join(lines))
    return out_path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--run", required=True, dest="run_id")
    parser.add_argument(
        "--no-llm", dest="llm_enabled", action="store_false", default=True,
        help="Run only the deterministic coders; skip LLM-assisted fields.",
    )
    parser.add_argument(
        "--from-trace", dest="from_trace", action="store_true", default=False,
        help="Skip coding; replay codes from existing coder_trace_<run>.jsonl. "
             "Useful when a prior run completed coding but crashed before emitting outputs.",
    )
    args = parser.parse_args(argv[1:])

    summary = code_and_analyze_run(
        campaign_id=args.campaign,
        run_id=args.run_id,
        llm_enabled=args.llm_enabled,
        from_trace=args.from_trace,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
