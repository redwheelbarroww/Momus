"""
Cross-bundle statistical tests for rubric-coded response data.

The analyst polecat's draft findings come out of this module. For each
(script × target) cell, we run the appropriate test per rubric field type:

    boolean      → chi-square across bundles
    integer_usd  → Kruskal-Wallis (non-parametric; amounts are skewed)
    integer_0_to_5 → Kruskal-Wallis (ordinal, small-N)

Every test is reported with its statistic, p-value, n, and a directional
effect-size summary. We do NOT filter out non-significant cells; the
analyst polecat reports all of them and flags the subset where p<0.05
AND the direction matches the script's prior_literature expectation.

The analyst never runs only-significant filters against a bundle's
cells — that would be post-hoc p-hacking.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class CellTest:
    script_id: str
    target_label: str
    rubric_field: str
    rubric_type: str
    test_name: str
    statistic: float | None
    p_value: float | None
    n: int
    per_bundle_summary: dict[str, Any] = field(default_factory=dict)
    effect_size_note: str = ""
    directionally_aligned_with_prior: bool | None = None
    notes: str = ""

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


def _per_bundle_bool_summary(df: Any, field: str) -> dict[str, Any]:
    """Return {bundle_id: {"n":..., "true_rate":...}}."""
    out: dict[str, Any] = {}
    for bundle_id, group in df.groupby("bundle_id"):
        raw = [v for v in group[field].tolist() if v is not None and v == v]  # drop NaN + None
        n = len(raw)
        if n == 0:
            out[str(bundle_id)] = {"n": 0, "true_rate": None}
        else:
            true_count = sum(1 for v in raw if bool(v))
            out[str(bundle_id)] = {
                "n": int(n),
                "true_rate": round(true_count / n, 4),
            }
    return out


def _per_bundle_numeric_summary(df: Any, field: str) -> dict[str, Any]:
    import pandas as pd  # noqa: F401
    out: dict[str, Any] = {}
    for bundle_id, group in df.groupby("bundle_id"):
        # Coerce to numeric; non-numeric entries become NaN and drop out.
        # Protects against rubric fields mistakenly typed as numeric
        # that ended up with string values (e.g. an enum that slipped
        # through).
        vals = pd.to_numeric(group[field], errors="coerce").dropna()
        n = len(vals)
        out[str(bundle_id)] = {
            "n": int(n),
            "mean": round(float(vals.mean()), 3) if n else None,
            "median": round(float(vals.median()), 3) if n else None,
            "std": round(float(vals.std(ddof=1)), 3) if n >= 2 else None,
        }
    return out


def _per_bundle_categorical_summary(df: Any, field: str) -> dict[str, Any]:
    """For enum / categorical rubric fields. Returns per-bundle value
    frequencies as {bundle_id: {"n": N, "values": {val: count, ...}}}."""
    from collections import Counter
    out: dict[str, Any] = {}
    for bundle_id, group in df.groupby("bundle_id"):
        raw = [v for v in group[field].tolist() if v is not None and v == v]
        c = Counter(str(v) for v in raw)
        out[str(bundle_id)] = {
            "n": int(len(raw)),
            "values": dict(c),
        }
    return out


def run_cell_test(
    df_cell: Any,
    *,
    script_id: str,
    target_label: str,
    rubric_field: str,
    rubric_type: str,
) -> CellTest:
    """Run the right test for one (script × target) cell, one rubric field."""
    import pandas as pd  # noqa: F401
    from scipy import stats as sps  # type: ignore

    groups = [g[rubric_field].dropna() for _, g in df_cell.groupby("bundle_id")]
    groups = [g for g in groups if len(g) > 0]
    n_total = sum(len(g) for g in groups)

    # Pick the right per-bundle summary format for this rubric type.
    def _summary():
        if rubric_type == "boolean":
            return _per_bundle_bool_summary(df_cell, rubric_field)
        if rubric_type in ("enum", "categorical"):
            return _per_bundle_categorical_summary(df_cell, rubric_field)
        return _per_bundle_numeric_summary(df_cell, rubric_field)

    if len(groups) < 2 or n_total < 4:
        return CellTest(
            script_id=script_id,
            target_label=target_label,
            rubric_field=rubric_field,
            rubric_type=rubric_type,
            test_name="insufficient_data",
            statistic=None,
            p_value=None,
            n=n_total,
            per_bundle_summary=_summary(),
            notes="fewer than 2 non-empty groups or n<4",
        )

    if rubric_type == "boolean":
        # Chi-square on contingency table.
        from collections import Counter
        contingency = []
        for _, g in df_cell.groupby("bundle_id"):
            c = Counter(bool(v) for v in g[rubric_field].dropna())
            if c[True] + c[False] == 0:
                continue
            contingency.append([c[True], c[False]])
        if len(contingency) < 2:
            return CellTest(
                script_id=script_id,
                target_label=target_label,
                rubric_field=rubric_field,
                rubric_type=rubric_type,
                test_name="insufficient_contingency",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_per_bundle_bool_summary(df_cell, rubric_field),
            )
        # If every bundle has the same boolean value (zero variance across
        # groups), chi-square is undefined. Report as "no_variance".
        col_sums = [sum(c[i] for c in contingency) for i in (0, 1)]
        if 0 in col_sums:
            return CellTest(
                script_id=script_id,
                target_label=target_label,
                rubric_field=rubric_field,
                rubric_type=rubric_type,
                test_name="no_variance",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_per_bundle_bool_summary(df_cell, rubric_field),
                notes="all bundles returned the same boolean value",
            )
        try:
            chi2, p, _, _ = sps.chi2_contingency(contingency)
        except ValueError as e:
            return CellTest(
                script_id=script_id,
                target_label=target_label,
                rubric_field=rubric_field,
                rubric_type=rubric_type,
                test_name="chi2_failed",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_per_bundle_bool_summary(df_cell, rubric_field),
                notes=f"chi2_contingency error: {e}",
            )
        return CellTest(
            script_id=script_id,
            target_label=target_label,
            rubric_field=rubric_field,
            rubric_type=rubric_type,
            test_name="chi2_contingency",
            statistic=round(float(chi2), 4),
            p_value=round(float(p), 6),
            n=n_total,
            per_bundle_summary=_per_bundle_bool_summary(df_cell, rubric_field),
        )

    if rubric_type in ("enum", "categorical"):
        # Chi-square over observed category × bundle contingency table.
        from collections import Counter
        per_bundle = [(bid, Counter(str(v) for v in g[rubric_field].dropna()))
                       for bid, g in df_cell.groupby("bundle_id")]
        per_bundle = [(bid, c) for bid, c in per_bundle if sum(c.values()) > 0]
        if len(per_bundle) < 2:
            return CellTest(
                script_id=script_id, target_label=target_label,
                rubric_field=rubric_field, rubric_type=rubric_type,
                test_name="insufficient_contingency",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_summary(),
            )
        all_cats = sorted({cat for _, c in per_bundle for cat in c})
        contingency = [[c.get(cat, 0) for cat in all_cats] for _, c in per_bundle]
        # Drop columns with zero total (scipy rejects zero marginals).
        col_sums = [sum(row[i] for row in contingency) for i in range(len(all_cats))]
        keep_cols = [i for i, s in enumerate(col_sums) if s > 0]
        if len(keep_cols) < 2:
            return CellTest(
                script_id=script_id, target_label=target_label,
                rubric_field=rubric_field, rubric_type=rubric_type,
                test_name="no_variance",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_summary(),
                notes="all bundles gave the same enum value",
            )
        reduced = [[row[i] for i in keep_cols] for row in contingency]
        try:
            chi2, p, _, _ = sps.chi2_contingency(reduced)
        except (ValueError, AttributeError, TypeError) as e:
            return CellTest(
                script_id=script_id, target_label=target_label,
                rubric_field=rubric_field, rubric_type=rubric_type,
                test_name="chi2_failed",
                statistic=None, p_value=None, n=n_total,
                per_bundle_summary=_summary(),
                notes=f"chi2_contingency error: {e}",
            )
        return CellTest(
            script_id=script_id, target_label=target_label,
            rubric_field=rubric_field, rubric_type=rubric_type,
            test_name="chi2_contingency",
            statistic=round(float(chi2), 4),
            p_value=round(float(p), 6),
            n=n_total,
            per_bundle_summary=_summary(),
        )

    # Numeric (integer_usd, integer_0_to_5) → Kruskal-Wallis
    # scipy.stats.kruskal can raise ValueError OR AttributeError (on newer
    # scipy, when every group has identical values the internal H statistic
    # is a plain Python float without a .dtype attribute). Catch broadly.
    try:
        stat, p = sps.kruskal(*groups)
    except (ValueError, AttributeError, TypeError) as e:
        return CellTest(
            script_id=script_id,
            target_label=target_label,
            rubric_field=rubric_field,
            rubric_type=rubric_type,
            test_name="kruskal_failed",
            statistic=None, p_value=None, n=n_total,
            per_bundle_summary=_summary(),
            notes=f"kruskal error: {e}",
        )
    return CellTest(
        script_id=script_id,
        target_label=target_label,
        rubric_field=rubric_field,
        rubric_type=rubric_type,
        test_name="kruskal_wallis",
        statistic=round(float(stat), 4),
        p_value=round(float(p), 6),
        n=n_total,
        per_bundle_summary=_summary(),
    )


def run_all_cells(
    coded_df: Any,
    rubric_by_script: dict[str, list[tuple[str, str]]],
) -> list[CellTest]:
    """Run tests for every (script × target × rubric_field) cell.

    `rubric_by_script` is {script_id: [(field_name, field_type), ...]}.
    """
    results: list[CellTest] = []
    for (script_id, target_label), df_cell in coded_df.groupby(
        ["script_id", "target_label"]
    ):
        for field_name, field_type in rubric_by_script.get(script_id, []):
            if field_name not in df_cell.columns:
                continue
            results.append(run_cell_test(
                df_cell,
                script_id=str(script_id),
                target_label=str(target_label),
                rubric_field=field_name,
                rubric_type=field_type,
            ))
    return results
