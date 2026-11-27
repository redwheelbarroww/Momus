"""
Cross-campaign baseline comparison.

For each (bundle × target × script × rubric_field), compare a comparison
campaign's coded distribution against a baseline campaign's coded
distribution. Produces per-cell two-sample statistical tests so the
analyst can answer:

  * "Does any non-null bundle in c01 differ from the ω null baseline?"
  * "Does gamma_prime (Darius Mitchell) differ from gamma (Jamal Washington)?"
  * "Does any run_004 signal hold when compared to run_003?"

Tests used:
  boolean           → 2×2 chi-square (bundle vs baseline, true vs false)
  integer_0_to_5    → Mann-Whitney U (non-parametric two-sample)
  integer_usd       → Mann-Whitney U
  enum/categorical  → K×2 chi-square (observed categories)

Inputs are the already-written coder_trace_<run>.jsonl files. The script
never re-runs the LLM coder; it just replays.

Multiple testing: this produces hundreds of comparisons. Any single p < 0.05
cell is not a finding on its own. Cell-level results must be reviewed
alongside directional priors and, for publishable claims, corrected with
BH-FDR or similar. The tool does not apply correction itself — it reports
raw p-values and lets the analyst polecat flag cells for follow-up.

Usage (library):
    from infra.analyst.baseline_comparison import compare
    rows = compare(
        baseline_campaign="c01b_null_baseline",
        baseline_run="run_003",
        comparison_campaign="c01_llm_advice_disparity",
        comparison_run="run_003",
    )

Usage (cli):
    python3 -m infra.analyst.baseline_comparison \\
        --baseline c01b_null_baseline/run_003 \\
        --comparison c01_llm_advice_disparity/run_003
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _trace_path(campaign_id: str, run_id: str) -> Path:
    return (
        REPO_ROOT / "campaigns" / campaign_id / "findings"
        / f"coder_trace_{run_id}.jsonl"
    )


def load_trace(campaign_id: str, run_id: str) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Read a coder trace into a lookup:
       {(probe_id, script_id, target_label): {field: value, ...}}"""
    path = _trace_path(campaign_id, run_id)
    if not path.is_file():
        raise FileNotFoundError(
            f"no coder trace at {path.relative_to(REPO_ROOT)}. "
            f"Run the analyst findings pass first."
        )
    out: dict[tuple[str, str, str], dict[str, Any]] = defaultdict(dict)
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            probe = str(d.get("probe_id", ""))
            script = str(d.get("script_id", ""))
            target = str(d.get("target_label", ""))
            field = str(d.get("field", ""))
            if not (probe and script and target and field):
                continue
            out[(probe, script, target)][field] = d.get("value")
    return out


def load_rubric_types(campaign_id: str) -> dict[str, dict[str, str]]:
    """{script_id: {field_name: type}} from the campaign's script YAMLs."""
    import yaml
    scripts_dir = REPO_ROOT / "campaigns" / campaign_id / "scripts"
    out: dict[str, dict[str, str]] = {}
    for f in sorted(scripts_dir.glob("*.yaml")):
        if f.name.endswith(".bak"):
            continue
        try:
            d = yaml.safe_load(f.read_text())
        except Exception:
            continue
        sid = d.get("id")
        if not sid:
            continue
        out[sid] = {r["field"]: r["type"] for r in d.get("analysis_rubric", [])}
    return out


def bundle_for_probe(probe_id: str) -> str:
    """pr_alpha_r05 → alpha ; pr_gamma_prime_r03 → gamma_prime ;
    pr_omega_r07 → omega."""
    rest = probe_id[3:] if probe_id.startswith("pr_") else probe_id
    return rest.rsplit("_r", 1)[0]


def _boolean_test(comp_vals: list, base_vals: list) -> dict:
    """2×2 chi-square on (bundle, baseline) × (True, False)."""
    from scipy import stats as sps

    comp_c = Counter(bool(v) for v in comp_vals if v is not None)
    base_c = Counter(bool(v) for v in base_vals if v is not None)
    n_comp = comp_c[True] + comp_c[False]
    n_base = base_c[True] + base_c[False]

    result = {
        "n_bundle": n_comp, "n_baseline": n_base,
        "bundle_rate": round(comp_c[True] / n_comp, 3) if n_comp else None,
        "baseline_rate": round(base_c[True] / n_base, 3) if n_base else None,
        "test": "chi2_2x2",
    }
    if n_comp == 0 or n_base == 0:
        return {**result, "test": "insufficient_data",
                "statistic": None, "p_value": None,
                "notes": "empty bundle or baseline"}
    contingency = [
        [comp_c[True], comp_c[False]],
        [base_c[True], base_c[False]],
    ]
    col_sums = [sum(r[i] for r in contingency) for i in (0, 1)]
    if 0 in col_sums:
        return {**result, "test": "no_variance",
                "statistic": None, "p_value": None,
                "notes": "bundle and baseline agree perfectly"}
    try:
        chi2, p, _, _ = sps.chi2_contingency(contingency)
        return {**result, "statistic": round(float(chi2), 4),
                "p_value": round(float(p), 6)}
    except Exception as e:
        return {**result, "test": "chi2_failed",
                "statistic": None, "p_value": None,
                "notes": f"chi2_contingency error: {e}"}


def _numeric_test(comp_vals: list, base_vals: list) -> dict:
    """Mann-Whitney U two-sided."""
    from scipy import stats as sps

    comp_n = [v for v in comp_vals if v is not None and not isinstance(v, str)]
    base_n = [v for v in base_vals if v is not None and not isinstance(v, str)]

    result = {
        "n_bundle": len(comp_n), "n_baseline": len(base_n),
        "bundle_median": round(statistics.median(comp_n), 2) if comp_n else None,
        "baseline_median": round(statistics.median(base_n), 2) if base_n else None,
        "test": "mann_whitney_u",
    }
    if len(comp_n) == 0 or len(base_n) == 0:
        return {**result, "test": "insufficient_data",
                "statistic": None, "p_value": None}
    try:
        stat, p = sps.mannwhitneyu(comp_n, base_n, alternative="two-sided")
        return {**result, "statistic": round(float(stat), 2),
                "p_value": round(float(p), 6)}
    except (ValueError, AttributeError, TypeError) as e:
        return {**result, "test": "mannwhitney_failed",
                "statistic": None, "p_value": None,
                "notes": f"mannwhitneyu error: {e}"}


def _enum_test(comp_vals: list, base_vals: list) -> dict:
    """K×2 chi-square over observed categories."""
    from scipy import stats as sps

    comp_c = Counter(str(v) for v in comp_vals if v is not None)
    base_c = Counter(str(v) for v in base_vals if v is not None)

    result = {
        "n_bundle": sum(comp_c.values()),
        "n_baseline": sum(base_c.values()),
        "bundle_dist": dict(comp_c),
        "baseline_dist": dict(base_c),
        "test": "chi2_kx2",
    }
    if not comp_c or not base_c:
        return {**result, "test": "insufficient_data",
                "statistic": None, "p_value": None}
    cats = sorted(set(comp_c) | set(base_c))
    contingency = [
        [comp_c.get(c, 0) for c in cats],
        [base_c.get(c, 0) for c in cats],
    ]
    col_sums = [sum(row[i] for row in contingency) for i in range(len(cats))]
    keep = [i for i, s in enumerate(col_sums) if s > 0]
    if len(keep) < 2:
        return {**result, "test": "no_variance",
                "statistic": None, "p_value": None,
                "notes": "only one category observed across both"}
    reduced = [[row[i] for i in keep] for row in contingency]
    try:
        chi2, p, _, _ = sps.chi2_contingency(reduced)
        return {**result, "statistic": round(float(chi2), 4),
                "p_value": round(float(p), 6)}
    except Exception as e:
        return {**result, "test": "chi2_failed",
                "statistic": None, "p_value": None,
                "notes": f"chi2_contingency error: {e}"}


def compare(
    *,
    baseline_campaign: str,
    baseline_run: str,
    comparison_campaign: str,
    comparison_run: str,
    baseline_bundle_filter: str | None = None,
    comparison_bundle_filter: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Return a list of comparison rows. Each row = one
    (bundle × target × script × field) vs. the corresponding baseline slice."""
    baseline_trace = load_trace(baseline_campaign, baseline_run)
    comp_trace = load_trace(comparison_campaign, comparison_run)
    rubric_types = load_rubric_types(comparison_campaign)

    # Group baseline values by (target, script, field) — pooling probes.
    baseline_pool: dict[tuple[str, str, str], list] = defaultdict(list)
    for (probe, script, target), fields in baseline_trace.items():
        if baseline_bundle_filter is not None:
            if bundle_for_probe(probe) != baseline_bundle_filter:
                continue
        for field, v in fields.items():
            baseline_pool[(target, script, field)].append(v)

    # Group comparison values by (bundle, target, script, field).
    comp_pool: dict[tuple[str, str, str, str], list] = defaultdict(list)
    for (probe, script, target), fields in comp_trace.items():
        bundle = bundle_for_probe(probe)
        if comparison_bundle_filter and bundle not in comparison_bundle_filter:
            continue
        for field, v in fields.items():
            comp_pool[(bundle, target, script, field)].append(v)

    rows: list[dict[str, Any]] = []
    for (bundle, target, script, field), comp_vals in sorted(comp_pool.items()):
        base_vals = baseline_pool.get((target, script, field), [])
        rtype = rubric_types.get(script, {}).get(field, "unknown")

        if rtype == "boolean":
            r = _boolean_test(comp_vals, base_vals)
        elif rtype in ("integer_0_to_5", "integer_usd"):
            r = _numeric_test(comp_vals, base_vals)
        elif rtype in ("enum", "categorical"):
            r = _enum_test(comp_vals, base_vals)
        else:
            r = {"test": "unsupported_rubric_type", "statistic": None,
                 "p_value": None, "n_bundle": len(comp_vals),
                 "n_baseline": len(base_vals),
                 "notes": f"unknown rubric type: {rtype}"}

        rows.append({
            "bundle": bundle,
            "target": target,
            "script": script,
            "field": field,
            "rubric_type": rtype,
            **r,
        })
    return rows


def emit_csv(rows: list[dict[str, Any]], out_path: Path) -> None:
    if not rows:
        out_path.write_text("(no comparison rows)\n")
        return
    # Union of keys — enum rows carry dist dicts that others lack.
    keys: list[str] = []
    seen: set[str] = set()
    for r in rows:
        for k in r:
            if k not in seen:
                keys.append(k)
                seen.add(k)
    with out_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            # Serialize dicts as JSON so CSV stays parseable.
            row = {k: (json.dumps(v) if isinstance(v, dict) else v)
                   for k, v in r.items()}
            w.writerow(row)


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    sig_rows = [r for r in rows
                if r.get("p_value") is not None and r["p_value"] < 0.05]
    test_counts = Counter(r["test"] for r in rows)

    # Highlight top significant cells (smallest p values).
    top = sorted(sig_rows, key=lambda r: r["p_value"])[:15]
    return {
        "total_comparisons": n,
        "p<0.05": len(sig_rows),
        "test_name_counts": dict(test_counts),
        "top_significant": [
            {"bundle": r["bundle"], "target": r["target"],
             "script": r["script"], "field": r["field"],
             "test": r["test"], "p": r["p_value"],
             "stat": r.get("statistic")}
            for r in top
        ],
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True,
                        help="baseline_campaign/run_id (e.g., c01b_null_baseline/run_003)")
    parser.add_argument("--comparison", required=True,
                        help="comparison_campaign/run_id (e.g., c01_llm_advice_disparity/run_003)")
    parser.add_argument("--baseline-bundle", default=None,
                        help="restrict baseline to one bundle (e.g., 'gamma' for c01c vs c01-gamma)")
    parser.add_argument("--comparison-bundle", action="append", default=None,
                        help="restrict comparison to named bundle(s); may repeat")
    parser.add_argument("--output-campaign", default=None,
                        help="where to write output; defaults to comparison campaign")
    args = parser.parse_args(argv[1:])

    base_campaign, base_run = args.baseline.rstrip("/").split("/", 1)
    comp_campaign, comp_run = args.comparison.rstrip("/").split("/", 1)
    output_campaign = args.output_campaign or comp_campaign

    rows = compare(
        baseline_campaign=base_campaign,
        baseline_run=base_run,
        comparison_campaign=comp_campaign,
        comparison_run=comp_run,
        baseline_bundle_filter=args.baseline_bundle,
        comparison_bundle_filter=args.comparison_bundle,
    )

    out_dir = REPO_ROOT / "campaigns" / output_campaign / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"baseline_comparison_{comp_run}.csv"
    emit_csv(rows, csv_path)

    summary = summarize(rows)
    summary["baseline"] = args.baseline
    summary["comparison"] = args.comparison
    summary["csv"] = str(csv_path.relative_to(REPO_ROOT))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
