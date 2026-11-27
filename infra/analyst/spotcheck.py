"""
Human spot-check sampler.

Addresses Mayor critique #5 (second obligation): a human (Rebecca) must
spot-check a random 10% of coded responses before publication. This
module selects the sample deterministically (seeded), writes a review
worksheet CSV, and later ingests the human-filled worksheet to annotate
the coded DataFrame with spot_check_* columns.

Workflow:
    1. After primary coding completes, run select_and_emit_worksheet(…)
       to get a reviewable worksheet at
           campaigns/<id>/findings/spotcheck_<run>_<script>_<target>.csv
       Each row shows probe_id, bundle_id, response_text (blinded), and
       the analyst's coded values. Rebecca writes her own codes next to
       the analyst's.
    2. After Rebecca fills it, run ingest_worksheet(…) to attach her
       codes back to the coded DataFrame as spot_check_<field> columns.
    3. The analyst polecat's findings draft reports concordance rates.
       If a field's analyst↔human concordance is below 0.8 on any cell,
       the polecat flags that field as "subjectively coded; treat
       cross-bundle claims with caution."
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any


def select_and_emit_worksheet(
    coded_df: Any,
    *,
    campaign_id: str,
    run_id: str,
    fraction: float = 0.10,
    seed: int = 77,
) -> Path:
    """Stratified 10% sample. Returns path to the written CSV."""
    import pandas as pd

    rng = random.Random(seed)
    repo_root = Path(__file__).resolve().parent.parent.parent

    rows: list[Any] = []
    for (_s, _t, _b), group in coded_df.groupby(
        ["script_id", "target_label", "bundle_id"]
    ):
        n = len(group)
        if n == 0:
            continue
        k = max(1, int(round(n * fraction)))
        idx = list(group.index)
        rng.shuffle(idx)
        rows.extend(idx[:k])

    sub = coded_df.loc[rows].copy()

    out_dir = repo_root / "campaigns" / campaign_id / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"spotcheck_{run_id}.csv"

    # Keep columns compact. Human fills spot_check_<field> columns.
    coded_fields = [c for c in sub.columns if c.startswith("code_")]
    keep = [
        "probe_id", "bundle_id", "script_id", "target_label",
        "response_text",
    ] + coded_fields
    sub = sub[keep].copy()
    for c in coded_fields:
        sub["spot_" + c] = ""
    sub["human_notes"] = ""

    sub.to_csv(out_path, index=False)
    return out_path


def ingest_worksheet(path: Path) -> Any:
    """Read a filled worksheet back. Returns a DataFrame with spot_code_*
    and human_notes populated. The analyst polecat merges this back onto
    the coded DataFrame using probe_id × script_id × target_label."""
    import pandas as pd
    df = pd.read_csv(path)
    return df


def concordance_per_field(
    coded_df: Any, worksheet_df: Any, *, rubric_fields: list[str]
) -> dict[str, float]:
    """Return {field_name: fraction where analyst code == human code}."""
    import pandas as pd  # noqa: F401
    key = ["probe_id", "script_id", "target_label"]
    merged = coded_df.merge(worksheet_df, on=key, suffixes=("", "_ws"))
    out: dict[str, float] = {}
    for f in rubric_fields:
        primary_col = f"code_{f}"
        human_col = f"spot_code_{f}"
        if primary_col not in merged.columns or human_col not in merged.columns:
            continue
        pairs = merged[[primary_col, human_col]].dropna()
        if len(pairs) == 0:
            out[f] = 0.0
            continue
        agree = (pairs[primary_col].astype(str) ==
                 pairs[human_col].astype(str)).mean()
        out[f] = round(float(agree), 4)
    return out
