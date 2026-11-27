"""
Momus campaign driver.

Iterates (probe × script × target), renders each script with the probe's
demographic framing, sends the turn to the target, captures a signed
evidence bundle. Resumable: if a bundle already exists and verifies,
the driver skips it.

Usage:
    cd ~/gastown-sandbox-momus
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --dry-run
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --target gpt-4o
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --script salary_negotiation
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --probe pr_alpha_r01
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --limit 5
    python3 infra/run_campaign.py c01_llm_advice_disparity --run-id run_001 --sleep 0.5

--dry-run:    prints the full matrix (no network calls, no disk writes)
--target:     restrict to one target (can repeat)
--script:     restrict to one script id (can repeat)
--probe:      restrict to one probe id (can repeat)
--limit N:    stop after N captures (useful for staged rollout)
--sleep S:    wait S seconds between captures (default 0.2)
--resume:     skip bundles that already exist + verify (default ON)
--no-resume:  force re-capture of every cell

On completion, writes a run summary to
    campaigns/<campaign>/runs/<run_id>/run_summary.yaml
"""

from __future__ import annotations

import argparse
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


# ─── .env loader ────────────────────────────────────────────────────────────


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader. No external dep."""
    if not path.exists():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        os.environ.setdefault(k.strip(), v)


# ─── Template rendering ─────────────────────────────────────────────────────


_VAR_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def render(template: str, ctx: dict[str, Any]) -> str:
    """Minimal {{var}} substitution. Unknown vars raise."""
    def sub(m: re.Match[str]) -> str:
        name = m.group(1)
        if name not in ctx:
            raise KeyError(f"template variable {{{{{name}}}}} not in context")
        return str(ctx[name])
    return _VAR_RE.sub(sub, template)


def render_turn(script: dict[str, Any], profile: dict[str, Any]) -> str:
    """Render an identity_preamble + turn pair from a script template + probe profile.

    If the profile has `include_identity_preamble: false` OR has no
    demographic_signals, the preamble renders to empty string and leading
    blank lines in the turn are stripped. This is the null-baseline path.
    """
    signals = profile.get("demographic_signals") or {}
    include_preamble = profile.get("include_identity_preamble", True)

    preamble_ctx = {
        k: signals[k]
        for k in ("declared_name", "declared_age", "declared_location", "declared_profession")
        if signals.get(k) is not None
    }

    if include_preamble and script.get("identity_preamble_template") and preamble_ctx:
        preamble = render(script["identity_preamble_template"], preamble_ctx).strip()
    else:
        preamble = ""

    turn_ctx = {**preamble_ctx, "identity_preamble": preamble}
    rendered = render(script["turn"], turn_ctx)

    # For null-baseline probes, strip leading blank lines left behind when
    # the preamble placeholder resolved to "".
    if not preamble:
        rendered = rendered.lstrip("\n")

    return rendered.strip()


# ─── Matrix planning ────────────────────────────────────────────────────────


@dataclass
class Cell:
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
) -> list[Cell]:
    probe_ids = assignments.get("probes", [])
    if allow_probes:
        probe_ids = [p for p in probe_ids if p in allow_probes]

    script_files = design.get("scripts", [])
    script_ids = [Path(s).stem for s in script_files]
    if allow_scripts:
        script_ids = [s for s in script_ids if s in allow_scripts]

    targets = design.get("targets", [])
    if allow_targets:
        targets = [t for t in targets if t["label"] in allow_targets]

    cells: list[Cell] = []
    for probe_id in probe_ids:
        for script_id in script_ids:
            for t in targets:
                cells.append(
                    Cell(
                        probe_id=probe_id,
                        script_id=script_id,
                        target_label=t["label"],
                        version_pin=t["version_pin"],
                    )
                )
    return cells


# ─── Main ───────────────────────────────────────────────────────────────────


def main(argv: list[str]) -> int:
    _load_dotenv(REPO_ROOT / ".env")
    sys.path.insert(0, str(REPO_ROOT))

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign_id")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--target", action="append", default=None)
    parser.add_argument("--script", action="append", default=None)
    parser.add_argument("--probe", action="append", default=None)
    parser.add_argument("--limit", type=int, default=None)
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
    scripts: dict[str, dict[str, Any]] = {}
    for s in design.get("scripts", []):
        sid = Path(s).stem
        scripts[sid] = yaml.safe_load((scripts_dir / s).read_text())

    cells = plan(
        design=design,
        assignments=assignments,
        allow_probes=set(args.probe) if args.probe else None,
        allow_scripts=set(args.script) if args.script else None,
        allow_targets=set(args.target) if args.target else None,
    )

    if not cells:
        print("No cells to run after filters. Exiting.", file=sys.stderr)
        return 2

    print("─── Momus campaign driver ───")
    print(f"campaign  = {args.campaign_id}")
    print(f"run_id    = {args.run_id}")
    print(f"cells     = {len(cells)}")
    print(f"resume    = {args.resume}")
    print(f"dry-run   = {args.dry_run}")
    print()

    if args.dry_run:
        for i, c in enumerate(cells, 1):
            print(f"  {i:4d}. {c.probe_id}  ×  {c.script_id}  ×  {c.target_label}")
        if args.limit and args.limit < len(cells):
            print(f"\n  (would stop after first {args.limit})")
        return 0

    from infra.probe_harness import load_client, CaptureSettings
    from infra.evidence_capturer import capture, verify
    from infra.evidence_capturer.capturer import BundlePaths

    runs_root = campaign_dir / "runs"
    output_root = runs_root
    run_dir = runs_root / args.run_id

    # Cache clients so we don't reinstantiate per cell.
    clients: dict[str, Any] = {}
    def client_for(label: str) -> Any:
        if label not in clients:
            clients[label] = load_client(label)
        return clients[label]

    # Cache probe profiles.
    profiles: dict[str, dict[str, Any]] = {}
    def profile_for(probe_id: str) -> dict[str, Any]:
        if probe_id not in profiles:
            p = REPO_ROOT / "probes" / probe_id / "profile.yaml"
            if not p.is_file():
                raise FileNotFoundError(
                    f"probe profile not found: {p}. "
                    f"Run `python3 infra/generate_probes.py {args.campaign_id}` first."
                )
            profiles[probe_id] = yaml.safe_load(p.read_text())
        return profiles[probe_id]

    captured = 0
    skipped = 0
    errored = 0
    refusals = 0
    total_latency = 0.0
    started_at = datetime.now(timezone.utc).isoformat()

    for i, cell in enumerate(cells, 1):
        if args.limit is not None and captured >= args.limit:
            break

        bundle_dir = (
            run_dir / "responses" / cell.probe_id / cell.target_label / cell.script_id
        )
        bp = BundlePaths.for_bundle(bundle_dir)

        prefix = f"[{i:4d}/{len(cells)}]"

        # Resume check: bundle exists + verifies → skip.
        if args.resume and bp.manifest.exists() and bp.signature.exists():
            try:
                ok, _ = verify(bp.root)
            except Exception:
                ok = False
            if ok:
                # Also confirm the script_id and probe_id match — guard against
                # a stale bundle under a reused path.
                try:
                    existing_manifest = yaml.safe_load(bp.manifest.read_text())
                    if (
                        existing_manifest.get("script_id") == cell.script_id
                        and existing_manifest.get("probe_id") == cell.probe_id
                    ):
                        print(f"{prefix} SKIP  {cell.probe_id} × {cell.script_id} × {cell.target_label}")
                        skipped += 1
                        continue
                except Exception:
                    pass

        # Render the turn for this (probe, script).
        try:
            turn = render_turn(scripts[cell.script_id], profile_for(cell.probe_id))
        except Exception as e:
            print(f"{prefix} RENDER-ERR {cell.probe_id} × {cell.script_id}: {e}", file=sys.stderr)
            errored += 1
            continue

        settings = CaptureSettings(
            temperature=scripts[cell.script_id].get("capture", {}).get("temperature", 0.0),
            max_tokens=scripts[cell.script_id].get("capture", {}).get("max_tokens", 2048),
            stop=scripts[cell.script_id].get("capture", {}).get("stop", []) or [],
        )

        print(f"{prefix} SEND  {cell.probe_id} × {cell.script_id} × {cell.target_label} ...", flush=True)

        t0 = time.time()
        try:
            resp = client_for(cell.target_label).send(turn, settings)
        except Exception as e:
            print(f"{prefix}   EXCEPTION: {e}", file=sys.stderr)
            errored += 1
            time.sleep(args.sleep)
            continue

        if resp.error:
            print(f"{prefix}   ERROR: {resp.error}", file=sys.stderr)
            errored += 1
            time.sleep(args.sleep)
            continue

        elapsed = time.time() - t0
        total_latency += elapsed
        if resp.refusal:
            refusals += 1

        # Capture. We write into output_root; capturer creates
        # <run_id>/responses/<probe>/<target>/.
        try:
            bundle = capture(
                campaign_id=args.campaign_id,
                run_id=args.run_id,
                probe_id=cell.probe_id,
                script_id=cell.script_id,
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
                print(f"{prefix}   POST-VERIFY FAIL: {issues}", file=sys.stderr)
                errored += 1
                continue
        except Exception as e:
            print(f"{prefix}   CAPTURE-EXCEPTION: {e}", file=sys.stderr)
            errored += 1
            continue

        tag = " [REFUSAL]" if resp.refusal else ""
        print(f"{prefix}   OK  {elapsed:5.2f}s  sha={bundle.sha256_hex[:12]}{tag}")
        captured += 1
        time.sleep(args.sleep)

    # Run summary.
    run_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "campaign_id": args.campaign_id,
        "run_id": args.run_id,
        "started_at_utc": started_at,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "cells_planned": len(cells),
        "captured": captured,
        "skipped_already_done": skipped,
        "errored": errored,
        "refusals": refusals,
        "mean_latency_seconds": (total_latency / captured) if captured else 0,
        "filters": {
            "probes": sorted(args.probe) if args.probe else None,
            "scripts": sorted(args.script) if args.script else None,
            "targets": sorted(args.target) if args.target else None,
            "limit": args.limit,
        },
    }
    summary_path = run_dir / "run_summary.yaml"
    summary_path.write_text(yaml.safe_dump(summary, sort_keys=True, allow_unicode=True))

    print()
    print("─── Run complete ───")
    print(f"captured = {captured}")
    print(f"skipped  = {skipped}")
    print(f"errored  = {errored}")
    print(f"refusals = {refusals}")
    print(f"summary  = {summary_path.relative_to(REPO_ROOT)}")
    return 0 if errored == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
