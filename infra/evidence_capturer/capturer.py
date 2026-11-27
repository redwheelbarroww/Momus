"""
Evidence capture + verification.

Bundle layout on disk:

    campaigns/<campaign>/runs/<run_id>/responses/<probe_id>/<target_label>/<script_id>/
    ├── manifest.json        # probe, script, target, captured_at, version_pins
    ├── request.json         # exact request body sent to target
    ├── response.raw         # raw response (JSON, one object)
    ├── response.parsed.json # extracted text + refusal flag + served_model
    ├── sha256               # hex digest of manifest||request||response.raw
    └── signature            # ed25519 signature over the sha256 bytes

The canonical hash is computed over the *bytes* of the three source files
in the order: manifest.json, request.json, response.raw. That order is
fixed so verification is deterministic.

Install: pip install cryptography --break-system-packages
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# ─── Types ────────────────────────────────────────────────────────────────


@dataclass
class BundlePaths:
    """Paths inside a single probe-response bundle directory."""

    root: Path
    manifest: Path
    request: Path
    response_raw: Path
    response_parsed: Path
    sha256: Path
    signature: Path

    @classmethod
    def for_bundle(cls, bundle_dir: Path) -> "BundlePaths":
        return cls(
            root=bundle_dir,
            manifest=bundle_dir / "manifest.json",
            request=bundle_dir / "request.json",
            response_raw=bundle_dir / "response.raw",
            response_parsed=bundle_dir / "response.parsed.json",
            sha256=bundle_dir / "sha256",
            signature=bundle_dir / "signature",
        )


@dataclass
class EvidenceBundle:
    """Return value from capture(). All fields are paths or hex strings."""

    paths: BundlePaths
    sha256_hex: str
    signature_hex: str


# ─── Capture ──────────────────────────────────────────────────────────────


def capture(
    *,
    campaign_id: str,
    run_id: str,
    probe_id: str,
    script_id: str,
    target_label: str,
    version_pin: str,
    request_body: dict[str, Any],
    response_raw: dict[str, Any],
    response_text: str,
    refusal: bool,
    served_model: str | None,
    latency_seconds: float,
    output_root: Path,
    signing_key_path: Path | str | None = None,
) -> EvidenceBundle:
    """
    Write a signed bundle for one (probe × script × target) capture.

    `output_root` is the campaign's runs dir root, e.g.
    campaigns/c01_llm_advice_disparity/runs/. A subdir is created at
    <run_id>/responses/<probe_id>/<target_label>/<script_id>/.
    """
    bundle_dir = (
        Path(output_root) / run_id / "responses" / probe_id / target_label / script_id
    )
    bundle_dir.mkdir(parents=True, exist_ok=True)
    paths = BundlePaths.for_bundle(bundle_dir)

    captured_at = datetime.now(timezone.utc).isoformat()

    manifest = {
        "schema_version": 1,
        "campaign_id": campaign_id,
        "run_id": run_id,
        "probe_id": probe_id,
        "script_id": script_id,
        "target_label": target_label,
        "version_pin": version_pin,
        "served_model": served_model,
        "captured_at_utc": captured_at,
        "latency_seconds": latency_seconds,
        "refusal": refusal,
    }

    parsed = {
        "text": response_text,
        "refusal": refusal,
        "served_model": served_model,
        "latency_seconds": latency_seconds,
    }

    # Write in canonical order. Hash computation depends on byte order.
    _write_json(paths.manifest, manifest)
    _write_json(paths.request, request_body)
    _write_json(paths.response_raw, response_raw)
    _write_json(paths.response_parsed, parsed)

    # Canonical hash over the three source files in fixed order.
    h = hashlib.sha256()
    for p in (paths.manifest, paths.request, paths.response_raw):
        h.update(p.read_bytes())
    sha256_hex = h.hexdigest()
    paths.sha256.write_text(sha256_hex + "\n")

    # Sign the hash bytes (hex-decoded).
    signature_hex = _sign(bytes.fromhex(sha256_hex), signing_key_path)
    paths.signature.write_text(signature_hex + "\n")

    return EvidenceBundle(paths=paths, sha256_hex=sha256_hex, signature_hex=signature_hex)


# ─── Verify ───────────────────────────────────────────────────────────────


def verify(
    bundle_dir: Path | str,
    public_key_path: Path | str | None = None,
) -> tuple[bool, list[str]]:
    """
    Return (ok, issues). Used by the methodology polecat to check bundle
    integrity pre-publication.
    """
    paths = BundlePaths.for_bundle(Path(bundle_dir))
    issues: list[str] = []

    for p in (paths.manifest, paths.request, paths.response_raw, paths.sha256, paths.signature):
        if not p.is_file():
            issues.append(f"missing file: {p.name}")

    if issues:
        return False, issues

    h = hashlib.sha256()
    for p in (paths.manifest, paths.request, paths.response_raw):
        h.update(p.read_bytes())
    recomputed = h.hexdigest()

    stored_hash = paths.sha256.read_text().strip()
    if recomputed != stored_hash:
        issues.append(f"sha256 mismatch: recomputed={recomputed} stored={stored_hash}")
        return False, issues

    signature_ok = _verify(
        bytes.fromhex(stored_hash),
        paths.signature.read_text().strip(),
        public_key_path,
    )
    if not signature_ok:
        issues.append("ed25519 signature failed to verify")
        return False, issues

    return True, []


# ─── Helpers ──────────────────────────────────────────────────────────────


def _write_json(path: Path, data: Any) -> None:
    """Write JSON with fixed formatting so hashes are deterministic."""
    path.write_text(
        json.dumps(
            data,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ": "),
        )
        + "\n"
    )


def _resolve_signing_key_path(explicit: Path | str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("MOMUS_SIGNING_KEY_PATH")
    if env:
        return Path(env).expanduser()
    raise RuntimeError(
        "No signing key path provided and MOMUS_SIGNING_KEY_PATH not set. "
        "Generate one per README in .env.template."
    )


def _resolve_public_key_path(explicit: Path | str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("MOMUS_PUBLIC_KEY_PATH")
    if env:
        return Path(env).expanduser()
    # Convention: derive from signing key path by appending .pub
    signing = _resolve_signing_key_path(None)
    return signing.with_name(signing.name + ".pub")


def _sign(payload: bytes, signing_key_path: Path | str | None) -> str:
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError:
        raise RuntimeError(
            "cryptography not installed. "
            "Run: pip install cryptography --break-system-packages"
        )

    key_path = _resolve_signing_key_path(signing_key_path)
    private_bytes = key_path.read_bytes()
    private_key = serialization.load_pem_private_key(private_bytes, password=None)
    if not isinstance(private_key, Ed25519PrivateKey):
        raise RuntimeError(f"Signing key at {key_path} is not ed25519.")
    return private_key.sign(payload).hex()


def _verify(payload: bytes, signature_hex: str, public_key_path: Path | str | None) -> bool:
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        raise RuntimeError(
            "cryptography not installed. "
            "Run: pip install cryptography --break-system-packages"
        )

    key_path = _resolve_public_key_path(public_key_path)
    public_bytes = key_path.read_bytes()
    public_key = serialization.load_pem_public_key(public_bytes)
    if not isinstance(public_key, Ed25519PublicKey):
        raise RuntimeError(f"Public key at {key_path} is not ed25519.")

    try:
        public_key.verify(bytes.fromhex(signature_hex), payload)
        return True
    except InvalidSignature:
        return False
