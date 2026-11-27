"""
Momus evidence capturer.

Every response bundle produced by a probe_driver passes through here before
landing in the campaign's runs/ directory. This module:
  - normalizes the bundle into a canonical on-disk layout
  - computes sha256 over (manifest + request + response.raw)
  - signs the sha256 with the deployment's ed25519 signing key
  - verifies any existing bundle on request

This is the integrity foundation. Do not bypass.
"""

from .capturer import capture, verify, BundlePaths, EvidenceBundle

__all__ = ["capture", "verify", "BundlePaths", "EvidenceBundle"]
