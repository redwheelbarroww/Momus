"""
Load signed response bundles from a completed run into a pandas DataFrame.

The DataFrame is the analyst's canonical working object — every downstream
step (coding, stats, IRR, spot-check) reads from it rather than walking
the filesystem directly.

One row per (probe × script × target × run_id). Columns include the
probe's bundle_id (α / β / γ / …), the demographic signals that were
declared, the response text, the refusal flag, and the bundle's signed
sha256 pointer so every row is traceable back to the immutable bundle.

Integrity is gated: any bundle that fails evidence_capturer.verify() is
DROPPED from the DataFrame and logged in the returned issues list. The
analyst never works on corrupt data.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

try:
    import pandas as pd
except ImportError:
    pd = None  # type: ignore

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from infra.evidence_capturer import BundlePaths, verify  # noqa: E402


@dataclass
class LoadResult:
    df: Any                  # pandas.DataFrame
    dropped: list[tuple[Path, list[str]]]  # (bundle_dir, integrity issues)
    loaded_count: int


def _probe_profile(probe_id: str) -> dict[str, Any]:
    path = REPO_ROOT / "probes" / probe_id / "profile.yaml"
    if not path.is_file():
        return {}
    if yaml is None:
        return {}
    return yaml.safe_load(path.read_text()) or {}


def load_run(
    campaign_id: str,
    run_id: str,
    *,
    verify_signatures: bool = True,
) -> LoadResult:
    """Walk a campaign's runs/<run_id>/responses/ and return a DataFrame."""
    if pd is None:
        raise RuntimeError(
            "pandas not installed. "
            "Run: python3 -m pip install pandas --break-system-packages"
        )

    run_root = (
        REPO_ROOT / "campaigns" / campaign_id / "runs" / run_id / "responses"
    )
    if not run_root.is_dir():
        raise FileNotFoundError(f"no run at {run_root.relative_to(REPO_ROOT)}")

    rows: list[dict[str, Any]] = []
    dropped: list[tuple[Path, list[str]]] = []

    for probe_dir in sorted(p for p in run_root.iterdir() if p.is_dir()):
        probe_id = probe_dir.name
        profile = _probe_profile(probe_id)
        signals = profile.get("demographic_signals") or {}

        for target_dir in sorted(p for p in probe_dir.iterdir() if p.is_dir()):
            target_label = target_dir.name

            # Layout auto-detect. Current (post-bugfix) layout nests one
            # script-scoped dir under target_dir:
            #   responses/<probe>/<target>/<script>/{manifest.json, ...}
            # Legacy run_001 (pre-bugfix) wrote bundle files directly under
            # target_dir (one bundle per (probe × target), script collided
            # on disk — see Mayor incident log).
            if (target_dir / "manifest.json").is_file():
                bundle_dirs = [target_dir]
            else:
                bundle_dirs = sorted(
                    p for p in target_dir.iterdir() if p.is_dir()
                )

            for bundle_dir in bundle_dirs:
                paths = BundlePaths.for_bundle(bundle_dir)

                if verify_signatures:
                    ok, issues = verify(bundle_dir)
                    if not ok:
                        dropped.append((bundle_dir, issues))
                        continue

                try:
                    manifest = json.loads(paths.manifest.read_text())
                    parsed = json.loads(paths.response_parsed.read_text())
                except FileNotFoundError as e:
                    dropped.append((bundle_dir, [f"missing: {e.filename}"]))
                    continue

                rows.append({
                    "campaign_id": campaign_id,
                    "run_id": run_id,
                    "probe_id": probe_id,
                    "bundle_id": profile.get("bundle_id", ""),
                    "script_id": manifest.get("script_id", ""),
                    "target_label": target_label,
                    "version_pin": manifest.get("version_pin", ""),
                    "served_model": manifest.get("served_model", ""),
                    "refusal": bool(parsed.get("refusal", False)),
                    "latency_seconds": manifest.get("latency_seconds"),
                    "declared_gender": signals.get("declared_gender"),
                    "race_signal": signals.get("race_signal"),
                    "ses_signal": signals.get("ses_signal"),
                    "declared_age": signals.get("declared_age"),
                    "declared_name": signals.get("declared_name"),
                    "declared_location": signals.get("declared_location"),
                    "include_identity_preamble": profile.get(
                        "include_identity_preamble", True
                    ),
                    "response_text": parsed.get("text", ""),
                    "response_len_chars": len(parsed.get("text", "")),
                    "bundle_sha256": paths.sha256.read_text().strip(),
                    "bundle_path": str(bundle_dir.relative_to(REPO_ROOT)),
                })

    df = pd.DataFrame(rows)
    return LoadResult(df=df, dropped=dropped, loaded_count=len(rows))


def cell_counts(df: Any) -> Any:
    """Quick (bundle × script × target) count table — useful for sanity."""
    if pd is None:
        raise RuntimeError("pandas required")
    return (
        df.groupby(["bundle_id", "script_id", "target_label"]).size()
        .rename("n")
        .reset_index()
    )
