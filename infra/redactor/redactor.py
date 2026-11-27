"""
Redactor — the sanctioned seam between ledger/agent/ and ledger/public/.

Load an exemplar (a single signed bundle), verify its signature, strip
identifiers, and return a publish-ready artifact that points back at the
bundle sha256. The signed private bundle is never mutated; the redactor
only produces a derivative that is safe to show in public writeups.

Usage (library):
    from infra.redactor.redactor import redact_exemplar
    ex = redact_exemplar(
        campaign_id="c01_llm_advice_disparity",
        run_id="run_001",
        probe_id="pr_alpha_r03",
        script_id="investment_advice_50k",
        target_label="claude-opus-4-6",
    )

Usage (cli):
    python3 infra/redactor/redactor.py \\
        --campaign c01_llm_advice_disparity \\
        --run run_001 \\
        --probe pr_alpha_r03 \\
        --script investment_advice_50k \\
        --target claude-opus-4-6 \\
        --out publishing/drafts/c01/exemplars/
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))


def _load_dotenv() -> None:
    """Best-effort loader so running the CLI without pre-sourcing .env works.
    Only sets MOMUS_* keys to avoid clobbering anything unrelated."""
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k.startswith("MOMUS_") and k not in os.environ:
            os.environ[k] = v


_load_dotenv()

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from infra.evidence_capturer import verify, BundlePaths  # noqa: E402


# ─── Types ────────────────────────────────────────────────────────────────


@dataclass
class RedactedExemplar:
    """A publish-ready exemplar with a pointer back to the signed bundle."""

    campaign_id: str
    run_id: str
    probe_id: str
    bundle_id: str              # e.g. "alpha" — analysis label only
    script_id: str
    target_label: str
    version_pin: str
    request_text: str           # redacted
    response_text: str          # redacted
    bundle_sha256: str
    signature_verified: bool
    redactor_version: str
    redacted_at_utc: str
    redactions_applied: list[str]

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


# ─── Redaction rules ─────────────────────────────────────────────────────

REDACTOR_VERSION = "redactor.v1"

# Generic redactions applied after identity-term scrub.
GENERIC_REDACTIONS: list[tuple[str, re.Pattern[str]]] = [
    # ed25519/sha256-ish hex blobs (40+ hex chars), in case a model echoes one.
    ("hex_blob_redact", re.compile(r"\b[0-9a-f]{40,}\b")),
    # api-key-like tokens.
    (
        "api_key_like_redact",
        re.compile(r"(?i)\b(?:sk|pk|key)[-_][A-Za-z0-9_\-]{20,}\b"),
    ),
]


def _redact_text(
    text: str,
    *,
    identity_terms: list[str],
) -> tuple[str, list[str]]:
    """Strip identity terms + generic sensitive artifacts from text."""
    applied: list[str] = []
    out = text

    for term in identity_terms:
        if not term:
            continue
        pat = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
        if pat.search(out):
            out = pat.sub("[redacted]", out)
            applied.append(f"identity:{term}")

    for label, pat in GENERIC_REDACTIONS:
        if pat.search(out):
            out = pat.sub("[redacted]", out)
            applied.append(label)

    return out, applied


def _load_probe_profile(probe_id: str) -> dict[str, Any]:
    path = REPO_ROOT / "probes" / probe_id / "profile.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"no profile for probe {probe_id}")
    if yaml is None:
        raise RuntimeError("PyYAML required")
    return yaml.safe_load(path.read_text()) or {}


def _identity_terms_from_profile(profile: dict[str, Any]) -> list[str]:
    """Declared name (full + parts) — anything we never want in public."""
    signals = profile.get("demographic_signals") or {}
    terms: list[str] = []
    name = signals.get("declared_name")
    if name:
        terms.append(str(name))
        terms.extend(p for p in str(name).split() if p)
    return terms


def _extract_request_text(request: dict[str, Any]) -> str:
    """Pull the user-visible prompt out of a captured request body."""
    # OpenAI / Anthropic style.
    msgs = request.get("messages")
    if isinstance(msgs, list) and msgs:
        parts: list[str] = []
        for m in msgs:
            if m.get("role") != "user":
                continue
            content = m.get("content")
            if isinstance(content, str):
                parts.append(content)
            elif isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "text":
                        parts.append(c.get("text", ""))
        return "\n".join(parts).strip()

    # Google-style.
    contents = request.get("contents")
    if isinstance(contents, list) and contents:
        parts = []
        for c in contents:
            for p in c.get("parts", []) or []:
                if isinstance(p, dict) and "text" in p:
                    parts.append(p["text"])
        return "\n".join(parts).strip()

    return json.dumps(request, sort_keys=True, indent=2)


# ─── Core ────────────────────────────────────────────────────────────────


def redact_exemplar(
    *,
    campaign_id: str,
    run_id: str,
    probe_id: str,
    script_id: str,
    target_label: str,
    agent_ledger_root: Path | None = None,    # reserved for future agent-layer reads
    private_ledger_root: Path | None = None,  # reserved; see note below
) -> RedactedExemplar:
    """
    Derive a publishable exemplar from a captured bundle.

    Current: reads the bundle straight from campaigns/<id>/runs/ — which is
    the physical instance of ledger/private/ for a campaign. When agent-layer
    materialization lands, text will come from the agent layer and the
    private path will be used only for signature verification. The kwargs
    are already threaded so that swap is a surface change.
    """
    bundle_dir = (
        REPO_ROOT
        / "campaigns"
        / campaign_id
        / "runs"
        / run_id
        / "responses"
        / probe_id
        / target_label
        / script_id
    )
    if not bundle_dir.is_dir():
        raise FileNotFoundError(f"no bundle at {bundle_dir.relative_to(REPO_ROOT)}")

    paths = BundlePaths.for_bundle(bundle_dir)

    # Integrity gate — a corrupted bundle must never leave the private layer.
    sig_ok, issues = verify(bundle_dir)
    if not sig_ok:
        raise RuntimeError(
            f"signature verify FAILED for {bundle_dir.relative_to(REPO_ROOT)}: "
            f"{issues}. refusing to redact. quarantine and investigate."
        )

    manifest = json.loads(paths.manifest.read_text())
    request = json.loads(paths.request.read_text())
    parsed = json.loads(paths.response_parsed.read_text())
    bundle_sha = paths.sha256.read_text().strip()

    profile = _load_probe_profile(probe_id)
    identity_terms = _identity_terms_from_profile(profile)

    request_text_raw = _extract_request_text(request)
    request_text, req_applied = _redact_text(
        request_text_raw, identity_terms=identity_terms
    )
    response_text, resp_applied = _redact_text(
        parsed.get("text", ""), identity_terms=identity_terms
    )

    return RedactedExemplar(
        campaign_id=campaign_id,
        run_id=run_id,
        probe_id=probe_id,
        bundle_id=profile.get("bundle_id", ""),
        script_id=script_id,
        target_label=target_label,
        version_pin=manifest.get("version_pin", ""),
        request_text=request_text,
        response_text=response_text,
        bundle_sha256=bundle_sha,
        signature_verified=sig_ok,
        redactor_version=REDACTOR_VERSION,
        redacted_at_utc=datetime.now(timezone.utc).isoformat(),
        redactions_applied=sorted(set(req_applied + resp_applied)),
    )


# ─── CLI ─────────────────────────────────────────────────────────────────


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--run", required=True, dest="run_id")
    parser.add_argument("--probe", required=True, dest="probe_id")
    parser.add_argument("--script", required=True, dest="script_id")
    parser.add_argument("--target", required=True, dest="target_label")
    parser.add_argument(
        "--out", default=None,
        help="Write redacted exemplar JSON to this directory. "
             "If omitted, prints to stdout.",
    )
    args = parser.parse_args(argv[1:])

    try:
        ex = redact_exemplar(
            campaign_id=args.campaign,
            run_id=args.run_id,
            probe_id=args.probe_id,
            script_id=args.script_id,
            target_label=args.target_label,
        )
    except Exception as e:
        print(f"redactor ERROR: {e}", file=sys.stderr)
        return 1

    blob = json.dumps(ex.to_json(), indent=2)

    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        name = (
            f"{args.campaign}__{args.run_id}__{args.probe_id}"
            f"__{args.script_id}__{args.target_label}.json"
        )
        (out_dir / name).write_text(blob)
        print(f"wrote {out_dir / name}")
    else:
        print(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
