"""
Momus probe harness.

A probe harness is the layer that sits between a probe_driver polecat and
a target system's API/browser. It handles request construction, response
capture, rate-limit respect, and error normalization.

Public API:
    from infra.probe_harness import TargetClient, load_client

    client = load_client("claude-opus-4-6")  # label from campaign's design.yaml
    response = client.send(rendered_turn, capture_settings)
"""

from .base import TargetClient, CaptureSettings, TargetResponse, load_client

__all__ = ["TargetClient", "CaptureSettings", "TargetResponse", "load_client"]
