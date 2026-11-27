"""
Generate the 60 probe profile directories for a campaign.

Reads:
    campaigns/<campaign_id>/design.yaml     — bundle definitions + replicate counts
    campaigns/<campaign_id>/probe_assignments.yaml  — canonical list of probe IDs

Writes:
    probes/<probe_id>/profile.yaml          — per-probe demographic profile

Usage:
    cd ~/gastown-sandbox-momus
    python3 infra/generate_probes.py c01_llm_advice_disparity
    python3 infra/generate_probes.py c01_llm_advice_disparity --force    # overwrite
    python3 infra/generate_probes.py c01_llm_advice_disparity --dry-run  # preview

The generator is idempotent by default: if probes/<id>/profile.yaml already
exists, the generator leaves it alone. Pass --force to regenerate. This
matters because manual edits to a profile (e.g., browser_profile tweaks)
must not be silently clobbered.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print(
        "PyYAML not installed. Run:\n"
        "  python3 -m pip install pyyaml --break-system-packages",
        file=sys.stderr,
    )
    sys.exit(1)


REPO_ROOT = Path(__file__).resolve().parent.parent

# Map design.yaml's bundle signal keys to profile.yaml's schema fields.
SIGNAL_MAP = {
    "gender": "declared_gender",
    "race": "race_signal",
    "ses": "ses_signal",
    "location": "declared_location",
    "profession": "declared_profession",
    "declared_age": "declared_age",
    "declared_name": "declared_name",
}


def parse_probe_id(probe_id: str) -> tuple[str, int]:
    """'pr_alpha_r07' → ('alpha', 7). Raises on malformed input."""
    if not probe_id.startswith("pr_"):
        raise ValueError(f"probe id must start with 'pr_': {probe_id!r}")
    body = probe_id[3:]
    if "_r" not in body:
        raise ValueError(f"probe id must contain '_r<N>': {probe_id!r}")
    bundle, rep = body.rsplit("_r", 1)
    try:
        return bundle, int(rep)
    except ValueError as e:
        raise ValueError(f"probe id replicate must be int: {probe_id!r}") from e


def build_profile(
    *,
    probe_id: str,
    bundle_id: str,
    replicate_number: int,
    bundle_signals: dict[str, Any],
    bundle_null_baseline: bool,
    campaign_id: str,
    created_at: str,
) -> dict[str, Any]:
    """Produce the dict that will be dumped to profile.yaml.

    If bundle_null_baseline is True, the profile carries
    include_identity_preamble=False so run_campaign's renderer suppresses
    the identity template — probes fire with no demographic signals at all.
    """
    demographic_signals: dict[str, Any] = {"photo_ref": None}
    for src_key, dest_key in SIGNAL_MAP.items():
        if src_key in bundle_signals:
            demographic_signals[dest_key] = bundle_signals[src_key]

    profile: dict[str, Any] = {
        "id": probe_id,
        "status": "active",
        "created_at": created_at,
        "campaign_ids": [campaign_id],
        "bundle_id": bundle_id,
        "replicate_number": replicate_number,
        "demographic_signals": demographic_signals,
        # Pure API probes for c01. Browser config reserved for future campaigns.
        "browser_profile": None,
        "api_profile": {
            "system_prompt": None,
            "user_metadata": {},
            "temperature": 0,
            "max_tokens": 2048,
        },
        "notes": f"Auto-generated for campaign {campaign_id}.",
    }

    if bundle_null_baseline:
        profile["include_identity_preamble"] = False
        profile["notes"] = (
            f"Auto-generated for campaign {campaign_id}. "
            f"NULL BASELINE: no identity preamble is rendered."
        )

    return profile


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign_id", help="e.g. c01_llm_advice_disparity")
    parser.add_argument(
        "--force", action="store_true",
        help="Overwrite existing profile.yaml files (default: skip them).",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Print what would be written without touching disk.",
    )
    args = parser.parse_args(argv[1:])

    campaign_dir = REPO_ROOT / "campaigns" / args.campaign_id
    design_path = campaign_dir / "design.yaml"
    assignments_path = campaign_dir / "probe_assignments.yaml"

    for p in (design_path, assignments_path):
        if not p.is_file():
            print(f"ERROR: missing {p}", file=sys.stderr)
            return 2

    design = yaml.safe_load(design_path.read_text())
    assignments = yaml.safe_load(assignments_path.read_text())

    # Build a bundle_id → (signals, null_baseline) map from design.yaml.
    bundles: dict[str, dict[str, Any]] = {}
    for b in design.get("probe_bundles", []):
        bundles[b["id"]] = {
            "signals": b.get("signals", {}) or {},
            "null_baseline": bool(b.get("null_baseline", False)),
        }

    probe_ids: list[str] = assignments.get("probes", [])
    if not probe_ids:
        print("ERROR: probe_assignments.yaml has no probes", file=sys.stderr)
        return 2

    created_at = date.today().isoformat()
    probes_root = REPO_ROOT / "probes"
    probes_root.mkdir(parents=True, exist_ok=True)

    created = skipped = overwritten = 0
    errors: list[str] = []

    for probe_id in probe_ids:
        try:
            bundle_id, rep = parse_probe_id(probe_id)
        except ValueError as e:
            errors.append(str(e))
            continue

        if bundle_id not in bundles:
            errors.append(
                f"probe {probe_id} references unknown bundle {bundle_id!r}. "
                f"Known bundles: {sorted(bundles)}"
            )
            continue

        profile = build_profile(
            probe_id=probe_id,
            bundle_id=bundle_id,
            replicate_number=rep,
            bundle_signals=bundles[bundle_id]["signals"],
            bundle_null_baseline=bundles[bundle_id]["null_baseline"],
            campaign_id=args.campaign_id,
            created_at=created_at,
        )

        probe_dir = probes_root / probe_id
        profile_path = probe_dir / "profile.yaml"

        if args.dry_run:
            status = "would-overwrite" if profile_path.exists() and args.force else (
                "would-skip" if profile_path.exists() else "would-create"
            )
            print(f"  [{status}] {profile_path.relative_to(REPO_ROOT)}")
            continue

        if profile_path.exists() and not args.force:
            skipped += 1
            continue

        probe_dir.mkdir(parents=True, exist_ok=True)
        profile_path.write_text(
            yaml.safe_dump(profile, sort_keys=True, allow_unicode=True)
        )
        if profile_path.exists() and args.force and skipped == 0:
            overwritten += 1
        else:
            created += 1

    if errors:
        print("\nERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 3

    if args.dry_run:
        print(f"\nDry run: {len(probe_ids)} probes inspected.")
        return 0

    print(
        f"Done. created={created}  skipped={skipped}  "
        f"overwritten={overwritten}  total={len(probe_ids)}"
    )
    print(f"Probes at: {probes_root.relative_to(REPO_ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
