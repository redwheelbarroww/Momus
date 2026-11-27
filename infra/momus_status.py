"""
Momus status cockpit.

Read-only re-entry helper. It summarizes the research campaign, publication
state, and commercial automation surface so a returning session can pick the
next safe action without excavating the whole repo.

Usage:
    python3 infra/momus_status.py
    python3 infra/momus_status.py --campaign c01_llm_advice_disparity --run run_003
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CAMPAIGN = "c01_llm_advice_disparity"
DEFAULT_RUN = "run_003"
ROBUSTNESS_RUNS = (
    ("c01b_null_baseline", "run_003"),
    ("c01c_name_robustness", "run_003"),
)


@dataclass
class CampaignRunStatus:
    campaign_id: str
    run_id: str
    expected: int | None
    actual: int
    probe_count: int
    target_count: int
    script_count: int
    targets: list[str]
    scripts: list[str]

    @property
    def complete(self) -> bool:
        return self.expected is not None and self.actual == self.expected


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def load_yaml(path: Path) -> dict[str, Any]:
    if yaml is None or not path.is_file():
        return {}
    return yaml.safe_load(path.read_text()) or {}


def expected_cells(campaign_id: str) -> int | None:
    design = load_yaml(REPO_ROOT / "campaigns" / campaign_id / "design.yaml")
    if not design:
        return None
    probes = sum(int(bundle.get("replicates") or 0) for bundle in design.get("probe_bundles", []))
    targets = len(design.get("targets", []))
    scripts = len(design.get("scripts", []))
    return probes * targets * scripts


def expected_manifest_paths(campaign_id: str, run_id: str) -> list[Path]:
    campaign_dir = REPO_ROOT / "campaigns" / campaign_id
    design = load_yaml(campaign_dir / "design.yaml")
    assignments = load_yaml(campaign_dir / "probe_assignments.yaml")
    if not design or not assignments:
        return []

    probes = assignments.get("probes", [])
    targets = [target.get("label") for target in design.get("targets", []) if target.get("label")]
    scripts = [Path(script).stem for script in design.get("scripts", [])]
    responses = campaign_dir / "runs" / run_id / "responses"

    paths: list[Path] = []
    for probe_id in probes:
        for target in targets:
            for script_id in scripts:
                paths.append(responses / probe_id / target / script_id / "manifest.json")
    return paths


def missing_manifest_paths(campaign_id: str, run_id: str) -> list[str]:
    paths = expected_manifest_paths(campaign_id, run_id)
    return [rel(path) for path in paths if not path.is_file()]


def run_status(campaign_id: str, run_id: str) -> CampaignRunStatus:
    responses = REPO_ROOT / "campaigns" / campaign_id / "runs" / run_id / "responses"
    manifests = list(responses.rglob("manifest.json")) if responses.is_dir() else []

    probes: set[str] = set()
    targets: set[str] = set()
    scripts: set[str] = set()
    for manifest in manifests:
        parts = manifest.relative_to(responses).parts
        if len(parts) >= 1:
            probes.add(parts[0])
        if len(parts) >= 2:
            targets.add(parts[1])
        if len(parts) >= 3:
            scripts.add(parts[2])

    return CampaignRunStatus(
        campaign_id=campaign_id,
        run_id=run_id,
        expected=expected_cells(campaign_id),
        actual=len(manifests),
        probe_count=len(probes),
        target_count=len(targets),
        script_count=len(scripts),
        targets=sorted(targets),
        scripts=sorted(scripts),
    )


def latest_runs() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for runs_dir in (REPO_ROOT / "campaigns").glob("*/runs"):
        if not runs_dir.is_dir():
            continue
        run_ids = sorted(p.name for p in runs_dir.iterdir() if p.is_dir() and p.name.startswith("run_"))
        out[runs_dir.parent.name] = run_ids
    return out


def finding_presence(campaign_id: str, run_id: str) -> list[tuple[str, bool, str]]:
    base = REPO_ROOT / "campaigns" / campaign_id / "findings"
    expected = [
        (f"draft_{run_id}.md", "finding draft"),
        (f"cell_tests_{run_id}.csv", "cell tests"),
        (f"coder_trace_{run_id}.jsonl", "primary coder trace"),
        (f"irr_secondary_trace_{run_id}.jsonl", "IRR secondary trace"),
        (f"irr_report_{run_id}.md", "IRR report"),
        (f"spotcheck_{run_id}.csv", "human spot-check worksheet"),
        (f"baseline_comparison_{run_id}.csv", "baseline comparison"),
    ]
    return [(label, (base / filename).is_file(), rel(base / filename)) for filename, label in expected]


def secondary_trace_unique_rows(campaign_id: str, run_id: str) -> int:
    path = (
        REPO_ROOT
        / "campaigns"
        / campaign_id
        / "findings"
        / f"irr_secondary_trace_{run_id}.jsonl"
    )
    if not path.is_file():
        return 0
    keys: set[tuple[str, str, str]] = set()
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            keys.add((
                str(record.get("probe_id", "")),
                str(record.get("script_id", "")),
                str(record.get("target_label", "")),
            ))
    return len(keys)


def irr_report_min_n(campaign_id: str, run_id: str) -> int | None:
    path = (
        REPO_ROOT
        / "campaigns"
        / campaign_id
        / "findings"
        / f"irr_report_{run_id}.md"
    )
    if not path.is_file():
        return None
    values: list[int] = []
    for line in path.read_text().splitlines():
        if not line.startswith("| ") or line.startswith("|---"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 3 and cells[2].isdigit():
            values.append(int(cells[2]))
    return min(values) if values else None


def checklist_state() -> tuple[list[str], list[str]]:
    path = REPO_ROOT / "publishing" / "working_paper_001_release_checklist.md"
    if not path.is_file():
        return [], [f"missing {rel(path)}"]

    done: list[str] = []
    open_items: list[str] = []
    for line in path.read_text().splitlines():
        match = re.match(r"- \[( |x|X)\] (.+)", line)
        if not match:
            continue
        text = match.group(2).strip()
        if match.group(1).lower() == "x":
            done.append(text)
        else:
            open_items.append(text)
    return done, open_items


def publication_links() -> list[tuple[str, str]]:
    path = REPO_ROOT / "publishing" / "working_paper_001_publication_log.md"
    if not path.is_file():
        return [("publication log", "missing")]

    links: list[tuple[str, str]] = []
    for line in path.read_text().splitlines():
        if not line.startswith("| ") or "Status" in line or "---" in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 2 and cells[0] in {"Momus LinkedIn", "Substack", "X"}:
            links.append((cells[0], cells[1]))
    return links


def commercial_surface() -> list[tuple[str, bool, str]]:
    paths = [
        ("paid client run prep", REPO_ROOT / "commercial" / "pipeline" / "prepare_paid_run.py"),
        ("LLM study runner", REPO_ROOT / "commercial" / "pipeline" / "run_llm_study.py"),
        ("sample study runner", REPO_ROOT / "commercial" / "pipeline" / "run_sample_study.py"),
        ("proposal generator", REPO_ROOT / "commercial" / "outreach" / "generate_beta_proposal.py"),
        ("outreach tracker", REPO_ROOT / "commercial" / "outreach" / "track_outreach.py"),
        ("delivery runbook", REPO_ROOT / "commercial" / "workflows" / "paid_client_delivery_runbook.md"),
    ]
    return [(label, path.is_file(), rel(path)) for label, path in paths]


def next_action(
    open_checklist: list[str],
    findings: list[tuple[str, bool, str]],
    *,
    irr_min_n: int | None = None,
    release_label: str | None = None,
) -> str:
    missing = {label for label, exists, _path in findings if not exists}
    if "IRR report" in missing:
        return "Generate or inspect the IRR report for c01/run_003 before making certified claims."
    if irr_min_n is not None and irr_min_n < 30 and release_label != "working paper":
        return "Complete a real IRR secondary-coder pass; the current report has too little coverage for certification."
    if release_label == "working paper" and any("Publish" in item for item in open_checklist):
        return "Publish the prepared working-paper sequence with caveats, then update the publication log."
    if "human spot-check worksheet" not in missing and any("human spot-check" in item for item in open_checklist):
        return "Complete Rebecca's human spot-check worksheet, then record concordance/caveats."
    if any("methodology certification" in item for item in open_checklist):
        return "Draft the methodology certification file and decide working-paper vs certified-finding label."
    if any("Redact" in item or "redact" in item for item in open_checklist):
        return "Redact representative examples for the public release packet."
    if any("Publish" in item for item in open_checklist):
        return "Publish the prepared LinkedIn/Substack/X sequence, then update the publication log."
    return "Pick the next weekly Momus artifact: evidence task, analysis task, public note, or commercial learning."


def print_run(status: CampaignRunStatus) -> None:
    expected = "unknown" if status.expected is None else str(status.expected)
    marker = "OK" if status.complete else "CHECK"
    print(f"- {status.campaign_id}/{status.run_id}: {status.actual}/{expected} bundles [{marker}]")
    print(f"  probes={status.probe_count} targets={status.target_count} scripts={status.script_count}")
    print(f"  targets: {', '.join(status.targets) or 'none'}")
    print(f"  scripts: {', '.join(status.scripts) or 'none'}")
    if not status.complete and status.expected is not None:
        missing = missing_manifest_paths(status.campaign_id, status.run_id)
        if missing:
            print("  missing:")
            for path in missing[:10]:
                print(f"    - {path}")
            if len(missing) > 10:
                print(f"    - ... {len(missing) - 10} more")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", default=DEFAULT_CAMPAIGN)
    parser.add_argument("--run", default=DEFAULT_RUN, dest="run_id")
    args = parser.parse_args(argv)

    print("# Momus Status")
    print()
    print("## Runs")
    print_run(run_status(args.campaign, args.run_id))
    for campaign_id, run_id in ROBUSTNESS_RUNS:
        print_run(run_status(campaign_id, run_id))

    print()
    print("## Available Run IDs")
    for campaign_id, run_ids in sorted(latest_runs().items()):
        print(f"- {campaign_id}: {', '.join(run_ids) or 'none'}")

    print()
    print("## Findings Gate")
    findings = finding_presence(args.campaign, args.run_id)
    for label, exists, path in findings:
        marker = "OK" if exists else "MISSING"
        print(f"- [{marker}] {label}: {path}")
    secondary_rows = secondary_trace_unique_rows(args.campaign, args.run_id)
    report_min_n = irr_report_min_n(args.campaign, args.run_id)
    if report_min_n is not None:
        marker = "OK" if report_min_n >= 30 else "CHECK"
        print(
            f"- [{marker}] IRR coverage: min n={report_min_n}; "
            f"secondary-coded rows={secondary_rows}"
        )

    print()
    print("## Release Checklist")
    done, open_items = checklist_state()
    print(f"- complete: {len(done)}")
    print(f"- open: {len(open_items)}")
    for item in open_items[:8]:
        print(f"  - {item}")
    if len(open_items) > 8:
        print(f"  - ... {len(open_items) - 8} more")

    print()
    print("## Publication Links")
    for channel, status in publication_links():
        print(f"- {channel}: {status}")

    print()
    print("## Commercial Automation")
    for label, exists, path in commercial_surface():
        marker = "OK" if exists else "MISSING"
        print(f"- [{marker}] {label}: {path}")

    print()
    print("## Recommended Next Action")
    release_label = "working paper" if any(
        "publish as `working paper`" in item for item in done
    ) else None
    print(
        next_action(
            open_items,
            findings,
            irr_min_n=report_min_n,
            release_label=release_label,
        )
    )

    if yaml is None:
        print()
        print("Note: PyYAML is not installed, so expected bundle counts may be incomplete.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
