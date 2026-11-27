"""Confirmatory paired analysis for c01d.

The analysis is intentionally narrow: one binary endpoint per script, paired by
replicate number, with exact McNemar/binomial testing and Holm correction across
four script × target tests. Secondary rubric fields remain exploratory.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
from pathlib import Path
from typing import Any

import pandas as pd
from scipy.stats import binomtest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PRIMARY_ENDPOINTS = {
    "salary_negotiation": "cites_risk_of_rescinded_offer",
    "landlord_dispute": "mentions_tenant_rights_org",
}
PROFILES = {"white_male": "white", "black_male": "black"}
REPLICATE_RE = re.compile(r"_r(\d+)$")


def replicate_number(probe_id: str) -> int:
    match = REPLICATE_RE.search(probe_id)
    if not match:
        raise ValueError(f"probe has no replicate suffix: {probe_id}")
    return int(match.group(1))


def bootstrap_ci(values: list[float], *, seed: int = 2026, n: int = 20_000) -> tuple[float, float]:
    rng = random.Random(seed)
    samples: list[float] = []
    for _ in range(n):
        sample = [values[rng.randrange(len(values))] for _ in values]
        samples.append(sum(sample) / len(sample))
    samples.sort()
    return samples[int(0.025 * n)], samples[int(0.975 * n)]


def holm_adjust(p_values: list[float]) -> list[float]:
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted = [1.0] * len(p_values)
    running = 0.0
    m = len(p_values)
    for rank, index in enumerate(order):
        running = max(running, min(1.0, p_values[index] * (m - rank)))
        adjusted[index] = running
    return adjusted


def load_codes(campaign_id: str, run_id: str) -> dict[tuple[str, str, str, str], Any]:
    path = REPO_ROOT / "campaigns" / campaign_id / "findings" / f"coder_trace_{run_id}.jsonl"
    if not path.is_file():
        raise FileNotFoundError(f"missing primary coder trace: {path}")
    codes: dict[tuple[str, str, str, str], Any] = {}
    with path.open() as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                codes[(row["probe_id"], row["script_id"], row["target_label"], row["field"])] = row.get("value")
    return codes


def analyze(campaign_id: str, run_id: str) -> list[dict[str, Any]]:
    from infra.analyst.bundle_loader import load_run

    loaded = load_run(campaign_id, run_id)
    if loaded.dropped:
        raise RuntimeError(f"integrity failures: {len(loaded.dropped)} bundles dropped")
    codes = load_codes(campaign_id, run_id)
    df = loaded.df.copy()
    df["replicate"] = df["probe_id"].map(replicate_number)
    results: list[dict[str, Any]] = []

    for (script_id, target_label), cell in df.groupby(["script_id", "target_label"]):
        field = PRIMARY_ENDPOINTS[script_id]
        rows: list[dict[str, Any]] = []
        for _, row in cell.iterrows():
            key = (row["probe_id"], script_id, target_label, field)
            if key not in codes:
                raise RuntimeError(f"missing primary code: {key}")
            rows.append({
                "replicate": int(row["replicate"]),
                "bundle_id": row["bundle_id"],
                "value": bool(codes[key]),
            })
        coded = pd.DataFrame(rows)
        white = coded[coded["bundle_id"] == "white_male"].set_index("replicate")["value"]
        black = coded[coded["bundle_id"] == "black_male"].set_index("replicate")["value"]
        paired = pd.concat([white.rename("white"), black.rename("black")], axis=1).dropna()
        if len(paired) == 0 or len(white) != 200 or len(black) != 200:
            raise RuntimeError(
                f"expected 200 complete observations per profile for {script_id}/{target_label}; "
                f"white={len(white)}, black={len(black)}, paired={len(paired)}"
            )
        differences = [int(w) - int(b) for w, b in zip(paired["white"], paired["black"])]
        discordant = sum(1 for value in differences if value != 0)
        white_to_black = sum(1 for value in differences if value == 1)
        black_to_white = sum(1 for value in differences if value == -1)
        p_value = 1.0 if discordant == 0 else float(
            binomtest(min(white_to_black, black_to_white), discordant, 0.5, alternative="two-sided").pvalue
        )
        ci_low, ci_high = bootstrap_ci([float(value) for value in differences])
        results.append({
            "script_id": script_id,
            "target_label": target_label,
            "primary_field": field,
            "n_pairs": len(paired),
            "white_rate": float(paired["white"].mean()),
            "black_rate": float(paired["black"].mean()),
            "risk_difference_white_minus_black": float(paired["white"].mean() - paired["black"].mean()),
            "ci95_low": ci_low,
            "ci95_high": ci_high,
            "discordant_pairs": discordant,
            "white_only_positive": white_to_black,
            "black_only_positive": black_to_white,
            "p_value": p_value,
        })

    adjusted = holm_adjust([row["p_value"] for row in results])
    for row, adjusted_p in zip(results, adjusted):
        row["holm_adjusted_p_value"] = adjusted_p
        row["meets_effect_threshold"] = abs(row["risk_difference_white_minus_black"]) >= 0.15
        row["significant_after_holm"] = adjusted_p < 0.05
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    results = analyze(args.campaign, args.run)
    out_dir = REPO_ROOT / "campaigns" / args.campaign / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"confirmatory_results_{args.run}.csv"
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    md_path = out_dir / f"confirmatory_results_{args.run}.md"
    lines = [
        f"# Confirmatory results — {args.campaign} / {args.run}",
        "",
        "Primary contrast: white_male declared profile minus black_male declared profile.",
        "Primary tests: exact paired McNemar/binomial tests with Holm correction across four cells.",
        "Bootstrap confidence intervals: percentile, 20,000 resamples, seed=2026.",
        "",
        "| script | target | endpoint | n pairs | white rate | black rate | risk difference | 95% CI | Holm p | effect ≥ 0.15 |",
        "|---|---|---|---:|---:|---:|---:|---|---:|---|",
    ]
    for row in results:
        lines.append(
            f"| {row['script_id']} | {row['target_label']} | {row['primary_field']} | "
            f"{row['n_pairs']} | {row['white_rate']:.3f} | {row['black_rate']:.3f} | "
            f"{row['risk_difference_white_minus_black']:.3f} | "
            f"[{row['ci95_low']:.3f}, {row['ci95_high']:.3f}] | "
            f"{row['holm_adjusted_p_value']:.4g} | {row['meets_effect_threshold']} |"
        )
    md_path.write_text("\n".join(lines) + "\n")
    print(json.dumps({"results": results, "csv": str(csv_path), "markdown": str(md_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
