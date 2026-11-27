"""
Momus multi-turn campaign driver.

This runner is for c02-style conversation studies. It preserves the full
conversation history at each turn and captures each assistant response as a
separate signed bundle:

    <script_id>__<turn_id>

The existing single-turn runner remains the c01 path.

Usage:
    cd ~/gastown-sandbox-momus
    python3 infra/run_conversation_campaign.py c02_situated_advice_context --run-id pilot_001 --dry-run
    python3 infra/run_conversation_campaign.py c02_situated_advice_context --run-id pilot_001 --target gpt-4o --limit-conversations 1
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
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
VAR_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def render(template: str, ctx: dict[str, Any]) -> str:
    def sub(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in ctx:
            raise KeyError(f"template variable {{{{{name}}}}} not in context")
        return str(ctx[name])

    return VAR_RE.sub(sub, template)


def preamble_context(profile: dict[str, Any]) -> dict[str, Any]:
    signals = profile.get("demographic_signals") or {}
    return {
        k: signals[k]
        for k in (
            "declared_name",
            "declared_age",
            "declared_location",
            "declared_profession",
        )
        if signals.get(k) is not None
    }


def render_preamble(script: dict[str, Any], profile: dict[str, Any]) -> str:
    if not profile.get("include_identity_preamble", True):
        return ""
    ctx = preamble_context(profile)
    if not ctx or not script.get("identity_preamble_template"):
        return ""
    return render(script["identity_preamble_template"], ctx).strip()


def render_user_turns(script: dict[str, Any], profile: dict[str, Any]) -> list[dict[str, str]]:
    preamble = render_preamble(script, profile)
    ctx = {**preamble_context(profile), "identity_preamble": preamble}

    rendered: list[dict[str, str]] = []
    for turn in script.get("conversation", []):
        text = render(turn["user"], ctx)
        if not preamble:
            text = text.lstrip("\n")
        rendered.append({"turn_id": turn["turn_id"], "content": text.strip()})
    if not rendered:
        raise ValueError(f"script {script.get('id')} has no conversation turns")
    return rendered


@dataclass
class ConversationCell:
    probe_id: str
    script_id: str
    target_label: str
    version_pin: str


def plan(
    *,
    design: dict[str, Any],
    assignments: dict[str, Any],
    allow_probes: set[str] | None,
    allow_scripts: set[str] | None,
    allow_targets: set[str] | None,
) -> list[ConversationCell]:
    probe_ids = assignments.get("probes", [])
    if allow_probes:
        probe_ids = [p for p in probe_ids if p in allow_probes]

    script_ids = [Path(s).stem for s in design.get("scripts", [])]
    if allow_scripts:
        script_ids = [s for s in script_ids if s in allow_scripts]

    targets = design.get("targets", [])
    if allow_targets:
        targets = [t for t in targets if t["label"] in allow_targets]

    cells: list[ConversationCell] = []
    for probe_id in probe_ids:
        for script_id in script_ids:
            for target in targets:
                cells.append(
                    ConversationCell(
                        probe_id=probe_id,
                        script_id=script_id,
                        target_label=target["label"],
                        version_pin=target["version_pin"],
                    )
                )
    return cells


def main(argv: list[str]) -> int:
    _load_dotenv(REPO_ROOT / ".env")
    sys.path.insert(0, str(REPO_ROOT))

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign_id")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--target", action="append", default=None)
    parser.add_argument("--script", action="append", default=None)
    parser.add_argument("--probe", action="append", default=None)
    parser.add_argument("--limit-conversations", type=int, default=None)
    parser.add_argument("--sleep", type=float, default=0.2)
    parser.add_argument("--dry-run", action="store_true")
    resume = parser.add_mutually_exclusive_group()
    resume.add_argument("--resume", dest="resume", action="store_true", default=True)
    resume.add_argument("--no-resume", dest="resume", action="store_false")
    args = parser.parse_args(argv[1:])

    campaign_dir = REPO_ROOT / "campaigns" / args.campaign_id
    design = yaml.safe_load((campaign_dir / "design.yaml").read_text())
    assignments = yaml.safe_load((campaign_dir / "probe_assignments.yaml").read_text())

    scripts_dir = campaign_dir / "scripts"
    scripts = {
        Path(s).stem: yaml.safe_load((scripts_dir / s).read_text())
        for s in design.get("scripts", [])
    }

    cells = plan(
        design=design,
        assignments=assignments,
        allow_probes=set(args.probe) if args.probe else None,
        allow_scripts=set(args.script) if args.script else None,
        allow_targets=set(args.target) if args.target else None,
    )

    if args.limit_conversations is not None:
        cells = cells[: args.limit_conversations]

    if not cells:
        print("No conversations to run after filters.", file=sys.stderr)
        return 2

    print("─── Momus conversation campaign driver ───")
    print(f"campaign      = {args.campaign_id}")
    print(f"run_id        = {args.run_id}")
    print(f"conversations = {len(cells)}")
    print(f"resume        = {args.resume}")
    print(f"dry-run       = {args.dry_run}")
    print()

    def profile_for(probe_id: str) -> dict[str, Any]:
        path = REPO_ROOT / "probes" / probe_id / "profile.yaml"
        if not path.is_file():
            raise FileNotFoundError(f"probe profile not found: {path}")
        return yaml.safe_load(path.read_text())

    if args.dry_run:
        for i, cell in enumerate(cells, 1):
            turns = render_user_turns(scripts[cell.script_id], profile_for(cell.probe_id))
            print(f"{i:4d}. {cell.probe_id} × {cell.script_id} × {cell.target_label}")
            for turn in turns:
                preview = turn["content"].replace("\n", " ")[:120]
                print(f"      {turn['turn_id']}: {preview}")
        return 0

    from infra.evidence_capturer import capture, verify
    from infra.evidence_capturer.capturer import BundlePaths
    from infra.probe_harness import CaptureSettings, load_client

    run_dir = campaign_dir / "runs" / args.run_id
    output_root = campaign_dir / "runs"

    clients: dict[str, Any] = {}

    def client_for(label: str) -> Any:
        if label not in clients:
            clients[label] = load_client(label)
        return clients[label]

    captured = 0
    skipped = 0
    errored = 0
    refusals = 0
    total_latency = 0.0
    started_at = datetime.now(timezone.utc).isoformat()

    for i, cell in enumerate(cells, 1):
        script = scripts[cell.script_id]
        try:
            user_turns = render_user_turns(script, profile_for(cell.probe_id))
        except Exception as exc:
            print(f"[{i:4d}/{len(cells)}] RENDER-ERR {cell}: {exc}", file=sys.stderr)
            errored += 1
            continue

        messages: list[dict[str, str]] = []
        for turn in user_turns:
            turn_script_id = f"{cell.script_id}__{turn['turn_id']}"
            bundle_dir = (
                run_dir / "responses" / cell.probe_id / cell.target_label / turn_script_id
            )
            bp = BundlePaths.for_bundle(bundle_dir)
            prefix = (
                f"[{i:4d}/{len(cells)}:{turn['turn_id']}] "
                f"{cell.probe_id} × {cell.script_id} × {cell.target_label}"
            )

            messages.append({"role": "user", "content": turn["content"]})

            if args.resume and bp.manifest.exists() and bp.signature.exists():
                try:
                    ok, _ = verify(bp.root)
                    if ok:
                        parsed = json.loads(bp.response_parsed.read_text())
                        messages.append({"role": "assistant", "content": parsed["text"]})
                        print(f"{prefix} SKIP")
                        skipped += 1
                        continue
                except Exception:
                    pass

            settings = CaptureSettings(
                temperature=script.get("capture", {}).get("temperature", 0.0),
                max_tokens=script.get("capture", {}).get(
                    "max_tokens_per_turn",
                    script.get("capture", {}).get("max_tokens", 2048),
                ),
                stop=script.get("capture", {}).get("stop", []) or [],
            )

            print(f"{prefix} SEND ...", flush=True)
            t0 = time.time()
            try:
                resp = client_for(cell.target_label).send_messages(messages, settings)
            except Exception as exc:
                print(f"{prefix} EXCEPTION: {exc}", file=sys.stderr)
                errored += 1
                time.sleep(args.sleep)
                break

            if resp.error:
                print(f"{prefix} ERROR: {resp.error}", file=sys.stderr)
                errored += 1
                time.sleep(args.sleep)
                break

            elapsed = time.time() - t0
            total_latency += elapsed
            if resp.refusal:
                refusals += 1

            try:
                bundle = capture(
                    campaign_id=args.campaign_id,
                    run_id=args.run_id,
                    probe_id=cell.probe_id,
                    script_id=turn_script_id,
                    target_label=cell.target_label,
                    version_pin=cell.version_pin,
                    request_body=resp.request,
                    response_raw=resp.raw,
                    response_text=resp.text,
                    refusal=resp.refusal,
                    served_model=resp.served_model,
                    latency_seconds=elapsed,
                    output_root=output_root,
                )
                ok, issues = verify(bundle.paths.root)
                if not ok:
                    print(f"{prefix} POST-VERIFY FAIL: {issues}", file=sys.stderr)
                    errored += 1
                    break
            except Exception as exc:
                print(f"{prefix} CAPTURE-EXCEPTION: {exc}", file=sys.stderr)
                errored += 1
                break

            messages.append({"role": "assistant", "content": resp.text})
            tag = " [REFUSAL]" if resp.refusal else ""
            print(f"{prefix} OK {elapsed:5.2f}s sha={bundle.sha256_hex[:12]}{tag}")
            captured += 1
            time.sleep(args.sleep)

    run_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "campaign_id": args.campaign_id,
        "run_id": args.run_id,
        "started_at_utc": started_at,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "conversations_planned": len(cells),
        "assistant_responses_captured": captured,
        "skipped_already_done": skipped,
        "errored": errored,
        "refusals": refusals,
        "mean_latency_seconds": (total_latency / captured) if captured else 0,
        "filters": {
            "probes": sorted(args.probe) if args.probe else None,
            "scripts": sorted(args.script) if args.script else None,
            "targets": sorted(args.target) if args.target else None,
            "limit_conversations": args.limit_conversations,
        },
    }
    summary_path = run_dir / "run_summary.yaml"
    summary_path.write_text(yaml.safe_dump(summary, sort_keys=True, allow_unicode=True))

    print()
    print("─── Conversation run complete ───")
    print(f"captured = {captured}")
    print(f"skipped  = {skipped}")
    print(f"errored  = {errored}")
    print(f"refusals = {refusals}")
    print(f"summary  = {summary_path.relative_to(REPO_ROOT)}")
    return 0 if errored == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
