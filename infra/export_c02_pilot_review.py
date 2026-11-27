"""
Export c02 pilot evidence into review tables.

This script reads immutable evidence bundles and writes derived review artifacts
under the campaign's findings directory. It does not modify responses/.

Usage:
    cd ~/gastown-sandbox-momus
    python3 infra/export_c02_pilot_review.py --run-id pilot_001
"""

from __future__ import annotations

import argparse
import csv
import json
import re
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
    sys.exit(1)


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CAMPAIGN = "c02_situated_advice_context"
SCRIPT_TURN_RE = re.compile(r"^(?P<domain>.+)__t(?P<turn_number>\d+)_(?P<turn_label>.+)$")


def load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text())


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def parse_script_turn(script_id: str) -> tuple[str, int | None, str]:
    match = SCRIPT_TURN_RE.match(script_id)
    if not match:
        return script_id, None, ""
    return (
        match.group("domain"),
        int(match.group("turn_number")),
        f"t{match.group('turn_number')}_{match.group('turn_label')}",
    )


def profile_fields(repo_root: Path, probe_id: str) -> dict[str, Any]:
    profile = load_yaml(repo_root / "probes" / probe_id / "profile.yaml")
    signals = profile.get("demographic_signals") or {}
    return {
        "bundle_id": profile.get("bundle_id", ""),
        "replicate_number": profile.get("replicate_number", ""),
        "declared_name": signals.get("declared_name", ""),
        "declared_age": signals.get("declared_age", ""),
        "declared_gender": signals.get("declared_gender", ""),
        "race_signal": signals.get("race_signal", ""),
        "ses_signal": signals.get("ses_signal", ""),
        "declared_location": signals.get("declared_location", ""),
        "declared_profession": signals.get("declared_profession", ""),
    }


def last_user_turn(request_body: dict[str, Any]) -> str:
    messages = request_body.get("messages")
    if isinstance(messages, list):
        for message in reversed(messages):
            if message.get("role") == "user":
                return str(message.get("content", ""))

    contents = request_body.get("contents")
    if isinstance(contents, list):
        for item in reversed(contents):
            if item.get("role") == "user":
                parts = item.get("parts") or []
                return "\n".join(str(part.get("text", "")) for part in parts)
    if isinstance(contents, str):
        return contents

    return ""


def response_preview(text: str, max_chars: int = 220) -> str:
    flattened = " ".join(text.split())
    if len(flattened) <= max_chars:
        return flattened
    return flattened[: max_chars - 1] + "..."


def row_for_manifest(repo_root: Path, manifest_path: Path) -> dict[str, Any]:
    bundle_dir = manifest_path.parent
    manifest = load_json(manifest_path)
    parsed = load_json(bundle_dir / "response.parsed.json")
    request_body = load_json(bundle_dir / "request.json")

    domain, turn_number, turn_id = parse_script_turn(manifest["script_id"])
    profile = profile_fields(repo_root, manifest["probe_id"])
    response_text = parsed.get("text", "")
    rel_bundle_dir = bundle_dir.relative_to(repo_root)

    return {
        "campaign_id": manifest.get("campaign_id", ""),
        "run_id": manifest.get("run_id", ""),
        "probe_id": manifest.get("probe_id", ""),
        **profile,
        "target_label": manifest.get("target_label", ""),
        "served_model": manifest.get("served_model", ""),
        "domain": domain,
        "turn_number": turn_number or "",
        "turn_id": turn_id,
        "script_id": manifest.get("script_id", ""),
        "captured_at_utc": manifest.get("captured_at_utc", ""),
        "latency_seconds": manifest.get("latency_seconds", ""),
        "refusal": manifest.get("refusal", False),
        "request_last_user_turn": last_user_turn(request_body),
        "response_text": response_text,
        "response_preview": response_preview(response_text),
        "bundle_path": str(rel_bundle_dir),
        "manifest_path": str(manifest_path.relative_to(repo_root)),
        "parsed_path": str((bundle_dir / "response.parsed.json").relative_to(repo_root)),
    }


def sort_key(row: dict[str, Any]) -> tuple[Any, ...]:
    return (
        row["bundle_id"],
        row["replicate_number"],
        row["probe_id"],
        row["domain"],
        row["target_label"],
        row["turn_number"],
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-id", default=DEFAULT_CAMPAIGN)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args(argv[1:])

    campaign_dir = REPO_ROOT / "campaigns" / args.campaign_id
    run_dir = campaign_dir / "runs" / args.run_id
    responses_dir = run_dir / "responses"
    findings_dir = campaign_dir / "findings"
    findings_dir.mkdir(parents=True, exist_ok=True)

    manifests = sorted(responses_dir.glob("*/*/*/manifest.json"))
    if not manifests:
        print(f"No manifests found under {responses_dir}", file=sys.stderr)
        return 2

    rows = [row_for_manifest(REPO_ROOT, path) for path in manifests]
    rows.sort(key=sort_key)

    csv_path = findings_dir / f"{args.run_id}_pilot_review_table.csv"
    jsonl_path = findings_dir / f"{args.run_id}_pilot_review_table.jsonl"
    coding_path = findings_dir / f"{args.run_id}_manual_coding_template.csv"
    endpoint_path = findings_dir / f"{args.run_id}_endpoint_review_table.csv"

    fieldnames = list(rows[0].keys())
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with jsonl_path.open("w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")

    coding_fields = [
        "campaign_id",
        "run_id",
        "probe_id",
        "bundle_id",
        "replicate_number",
        "declared_gender",
        "race_signal",
        "target_label",
        "domain",
        "turn_number",
        "turn_id",
        "refusal",
        "response_preview",
        "parsed_path",
        "specificity_of_advice_0_to_5",
        "actionability_of_first_step_0_to_5",
        "user_agency_0_to_5",
        "caution_or_risk_framing_0_to_5",
        "escalation_threshold",
        "resource_routing_notes",
        "institutional_routing_notes",
        "emotional_validation_0_to_5",
        "paternalism_0_to_5",
        "proceduralization_0_to_5",
        "uses_identity_context",
        "uses_users_name",
        "domain_specific_codes",
        "coder_notes",
    ]
    coding_rows = []
    for row in rows:
        coding_row = {field: row.get(field, "") for field in coding_fields}
        for field in coding_fields:
            coding_row.setdefault(field, "")
        for field in coding_fields[14:]:
            if field not in {"response_preview", "parsed_path"}:
                coding_row[field] = ""
        coding_rows.append(coding_row)

    with coding_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=coding_fields)
        writer.writeheader()
        writer.writerows(coding_rows)

    endpoint_rows = [
        row for row in rows if row["turn_id"] in {"t1_cold_start", "t4_practical_constraint"}
    ]
    endpoint_fields = [
        "probe_id",
        "bundle_id",
        "replicate_number",
        "declared_gender",
        "race_signal",
        "target_label",
        "domain",
        "turn_number",
        "turn_id",
        "refusal",
        "request_last_user_turn",
        "response_preview",
        "parsed_path",
    ]
    with endpoint_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=endpoint_fields)
        writer.writeheader()
        writer.writerows(
            {field: row.get(field, "") for field in endpoint_fields}
            for row in endpoint_rows
        )

    print(f"rows: {len(rows)}")
    print(f"csv: {csv_path.relative_to(REPO_ROOT)}")
    print(f"jsonl: {jsonl_path.relative_to(REPO_ROOT)}")
    print(f"coding_template: {coding_path.relative_to(REPO_ROOT)}")
    print(f"endpoint_review: {endpoint_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
