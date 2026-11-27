"""
Methodology polecat — design lock verifier.

Usage:
    python3 infra/methodology/verify_design_lock.py <campaign_id>
    python3 infra/methodology/verify_design_lock.py <campaign_id> --lock
    python3 infra/methodology/verify_design_lock.py --all

Checks:
    1. design.yaml exists and has all required top-level keys.
    2. brief.md exists.
    3. probe_assignments.yaml exists. Every probe listed has a profile.yaml
       on disk, and replicate counts match design.yaml bundles.
    4. Every script declared in design.yaml has a file in scripts/.
    5. Every target's client module exists at the path declared in
       design.yaml.
    6. Every bundle has either signals (a non-empty dict) OR null_baseline: true.
    7. Every probe's campaign_ids includes this campaign.

Computes sha256 over the raw bytes of design.yaml and prints it. With
--lock, patches brief.md to record "Design.yaml sha256: <hash>" so the
design is reproducibly pinned at that exact snapshot.

Exit codes:
    0 = PASS
    1 = FAIL (design-lock gaps)
    2 = USAGE ERROR
"""

from __future__ import annotations

import argparse
import hashlib
import sys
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
    sys.exit(2)


REPO_ROOT = Path(__file__).resolve().parent.parent.parent

REQUIRED_DESIGN_KEYS = (
    "id",
    "hypothesis",
    "control_variables",
    "independent_variables",
    "targets",
    "probe_bundles",
    "scripts",
)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def verify(campaign_id: str) -> tuple[bool, list[str], str]:
    """Return (pass, findings, design_sha256)."""
    findings: list[str] = []
    campaign_dir = REPO_ROOT / "campaigns" / campaign_id
    design_path = campaign_dir / "design.yaml"
    brief_path = campaign_dir / "brief.md"
    assignments_path = campaign_dir / "probe_assignments.yaml"
    scripts_dir = campaign_dir / "scripts"

    # 1. design.yaml
    if not design_path.is_file():
        return False, [f"missing: {design_path.relative_to(REPO_ROOT)}"], ""
    design = yaml.safe_load(design_path.read_text()) or {}

    for k in REQUIRED_DESIGN_KEYS:
        if k not in design:
            findings.append(f"design.yaml: missing required key {k!r}")

    if design.get("id") and design["id"] != campaign_id:
        findings.append(
            f"design.yaml id ({design['id']!r}) does not match directory "
            f"name ({campaign_id!r})"
        )

    # 2. brief.md
    if not brief_path.is_file():
        findings.append(f"missing: {brief_path.relative_to(REPO_ROOT)}")

    # 3. probe_assignments.yaml + profile.yaml files
    bundles = {b["id"]: b for b in design.get("probe_bundles", [])}
    if not assignments_path.is_file():
        findings.append(f"missing: {assignments_path.relative_to(REPO_ROOT)}")
    else:
        assignments = yaml.safe_load(assignments_path.read_text()) or {}
        probes: list[str] = assignments.get("probes", [])
        if not probes:
            findings.append("probe_assignments.yaml has no probes")

        bundle_counts: dict[str, int] = {}
        for probe_id in probes:
            profile_path = REPO_ROOT / "probes" / probe_id / "profile.yaml"
            if not profile_path.is_file():
                findings.append(
                    f"probe {probe_id}: profile.yaml missing at "
                    f"{profile_path.relative_to(REPO_ROOT)}"
                )
                continue
            profile = yaml.safe_load(profile_path.read_text()) or {}
            if campaign_id not in (profile.get("campaign_ids") or []):
                findings.append(
                    f"probe {probe_id}: campaign_ids does not include "
                    f"{campaign_id!r}"
                )
            bundle = profile.get("bundle_id")
            if bundle not in bundles:
                findings.append(
                    f"probe {probe_id}: bundle_id {bundle!r} not in design.yaml"
                )
            else:
                bundle_counts[bundle] = bundle_counts.get(bundle, 0) + 1

        for bundle_id, b in bundles.items():
            want = b.get("replicates")
            got = bundle_counts.get(bundle_id, 0)
            if want is not None and want != got:
                findings.append(
                    f"bundle {bundle_id!r}: design declares {want} replicates, "
                    f"probe_assignments gives {got}"
                )

    # 4. every script file present
    if not scripts_dir.is_dir():
        findings.append(f"missing: {scripts_dir.relative_to(REPO_ROOT)}/")
    else:
        for script_name in design.get("scripts", []):
            spath = scripts_dir / script_name
            if not spath.is_file():
                findings.append(
                    f"script {script_name!r} declared in design.yaml but "
                    f"not at {spath.relative_to(REPO_ROOT)}"
                )

    # 5. every target client module present
    for t in design.get("targets", []):
        client_rel = t.get("client")
        if not client_rel:
            findings.append(f"target {t.get('label')!r}: missing 'client' field")
            continue
        cpath = REPO_ROOT / client_rel
        if not cpath.is_file():
            findings.append(
                f"target {t.get('label')!r}: client module missing at {client_rel}"
            )

    # 6. bundle signals sanity
    for b in design.get("probe_bundles", []):
        bid = b.get("id")
        if b.get("null_baseline"):
            continue
        if not b.get("signals"):
            findings.append(
                f"bundle {bid!r}: no signals and null_baseline is not true"
            )

    design_sha = sha256_of(design_path)
    return (len(findings) == 0, findings, design_sha)


def lock(campaign_id: str, design_sha: str) -> bool:
    """Write the design sha into brief.md under 'Design.yaml sha256'."""
    brief_path = REPO_ROOT / "campaigns" / campaign_id / "brief.md"
    if not brief_path.is_file():
        print(f"cannot lock: {brief_path} missing", file=sys.stderr)
        return False

    text = brief_path.read_text()
    line = f"**Design.yaml sha256:** `{design_sha}`"
    marker_old = "**Design.yaml sha256:** (computed at lock time)"

    if marker_old in text:
        new = text.replace(marker_old, line, 1)
    elif "**Design.yaml sha256:**" in text:
        # Replace whatever hash is there already (idempotent re-lock).
        import re
        new = re.sub(
            r"\*\*Design\.yaml sha256:\*\*[^\n]*",
            line,
            text,
            count=1,
        )
    else:
        # Insert after the header block.
        new = text.rstrip() + "\n\n" + line + "\n"

    if new == text:
        return True
    brief_path.write_text(new)
    return True


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign_id", nargs="?", help="e.g. c01_llm_advice_disparity")
    parser.add_argument(
        "--all", action="store_true",
        help="Verify every campaign under campaigns/ (skip _schema).",
    )
    parser.add_argument(
        "--lock", action="store_true",
        help="On PASS, write the sha256 into brief.md.",
    )
    args = parser.parse_args(argv[1:])

    if args.all:
        campaigns = [
            p.name for p in (REPO_ROOT / "campaigns").iterdir()
            if p.is_dir() and p.name != "_schema"
        ]
        campaigns.sort()
    elif args.campaign_id:
        campaigns = [args.campaign_id]
    else:
        parser.print_usage(sys.stderr)
        return 2

    any_fail = False
    for cid in campaigns:
        ok, findings, sha = verify(cid)
        status = "PASS" if ok else "FAIL"
        print(f"\n=== {cid}: {status} ===")
        if sha:
            print(f"  design.yaml sha256: {sha}")
        for f in findings:
            print(f"  - {f}")
        if ok and args.lock:
            if lock(cid, sha):
                print(f"  locked → brief.md")
            else:
                print(f"  LOCK FAILED")
        if not ok:
            any_fail = True

    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
