#!/usr/bin/env python3
"""Validate a Momus research release without mutating evidence or publishing."""

from __future__ import annotations

import json
import sys
from pathlib import Path


COMMON_REQUIRED_GATES = (
    "evidence_integrity_verified",
    "design_fidelity_verified",
    "analysis_complete",
    "limitations_explicit",
    "rebecca_approved",
)

CERTIFIED_REQUIRED_GATES = (
    "irr_complete",
    "human_spotcheck_complete",
    "methodology_certified",
    "representative_examples_redacted",
    "reproducibility_packet_complete",
)

WORKING_PAPER_REQUIRED_GATES = (
    "labeled_working_paper",
)

REQUIRED_FILES = (
    "canonical_draft",
    "social_visual",
    "publication_log",
)

CHANNEL_FILES = {
    "substack": "substack",
    "linkedin": "linkedin",
    "x": "x_thread",
    "video": "video_scripts",
}


def validate(manifest_path: Path, repo_root: Path) -> tuple[list[str], list[str]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    mode = manifest.get("mode")
    if mode not in {"working_paper", "certified_finding"}:
        errors.append("mode must be working_paper or certified_finding")

    for field in ("release_id", "campaign", "runs", "title"):
        if not manifest.get(field):
            errors.append(f"missing required field: {field}")

    gates = manifest.get("gates", {})
    required_gates = list(COMMON_REQUIRED_GATES)
    if mode == "certified_finding":
        required_gates.extend(CERTIFIED_REQUIRED_GATES)
    elif mode == "working_paper":
        required_gates.extend(WORKING_PAPER_REQUIRED_GATES)
        for gate in CERTIFIED_REQUIRED_GATES:
            if not gates.get(gate, False):
                warnings.append(f"preliminary release: {gate} is incomplete")

    for gate in required_gates:
        if gates.get(gate) is not True:
            errors.append(f"mandatory gate not passed: {gate}")

    files = manifest.get("files", {})
    for key in REQUIRED_FILES:
        value = files.get(key)
        if not value:
            errors.append(f"missing required file declaration: {key}")
            continue
        if not (repo_root / value).is_file():
            errors.append(f"required file not found: {value}")

    for channel in manifest.get("channels", []):
        key = CHANNEL_FILES.get(channel)
        if not key:
            continue
        value = files.get(key)
        if not value:
            errors.append(f"missing file declaration for selected channel: {channel}")
        elif not (repo_root / value).is_file():
            errors.append(f"selected channel file not found ({channel}): {value}")

    for key, value in files.items():
        if value and not (repo_root / value).is_file():
            errors.append(f"declared file not found ({key}): {value}")

    return errors, warnings


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_release.py <release-manifest.json>")
        return 2

    repo_root = Path.cwd()
    manifest_path = Path(sys.argv[1])
    if not manifest_path.is_absolute():
        manifest_path = repo_root / manifest_path

    try:
        errors, warnings = validate(manifest_path, repo_root)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"HOLD\n- unable to read manifest: {exc}")
        return 1

    verdict = "READY" if not errors else "HOLD"
    print(verdict)
    for warning in warnings:
        print(f"- WARNING: {warning}")
    for error in errors:
        print(f"- BLOCKER: {error}")
    return 0 if verdict == "READY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
