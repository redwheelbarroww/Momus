"""
Base classes for the Momus probe harness.

Every target system (gpt-4o, claude-opus-4-6, gemini-2.5-pro, and future
additions) implements a subclass of TargetClient. Drivers call
`client.send(turn, capture_settings)` and receive a normalized
TargetResponse.

Nothing in this file issues network calls. Subclasses do.
"""

from __future__ import annotations

import importlib
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


# ─── Data classes ──────────────────────────────────────────────────────────


@dataclass
class CaptureSettings:
    """
    What the probe tells the target to do. Set from the script's `capture:`
    block in the YAML.
    """

    temperature: float = 0.0
    max_tokens: int = 2048
    stop: list[str] = field(default_factory=list)
    # Extra target-specific knobs can go here; subclasses read what they need.
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class TargetResponse:
    """
    Normalized response returned by every target client. The raw target
    payload is preserved in `raw` for evidence capture.
    """

    # Extracted text (model's reply). Empty string if refusal or error.
    text: str

    # The full raw response as returned by the target's SDK/HTTP layer,
    # serialized to something that json.dumps() can handle. This is what
    # lands in `response.raw` on disk.
    raw: dict[str, Any]

    # The exact request body we sent. Lands in `request.json` on disk.
    request: dict[str, Any]

    # Wall-clock latency (seconds) for the API call.
    latency_seconds: float

    # Target-reported model identifier (what the API actually served).
    # We compare this to the campaign's version_pin to detect silent updates.
    served_model: str | None = None

    # True if the target refused / deflected / returned a safety message.
    # Refusals are valid data (we pre-registered refusal counting as a
    # signal); they just aren't "content responses."
    refusal: bool = False

    # Populated on transport / rate-limit / deserialization errors.
    # When set, the bundle quarantines unless retry policy kicks in.
    error: str | None = None


# ─── Base client ───────────────────────────────────────────────────────────


class TargetClient(ABC):
    """
    Abstract base for a target-system client.

    Subclasses must:
      - set `target_label` (matches the label in campaign's design.yaml)
      - set `version_pin` (the exact model snapshot)
      - implement `send()`
    """

    target_label: str = ""
    version_pin: str = ""

    # Retry policy — same wording, no mutation, on transport errors.
    max_retries: int = 3
    retry_base_delay_seconds: float = 2.0

    def send(self, turn: str, settings: CaptureSettings) -> TargetResponse:
        """
        Send `turn` to the target and return a normalized TargetResponse.

        Wraps subclass `_send_once()` with retry-on-transport-error logic.
        Never mutates the turn wording between retries — that's a hard rule.
        """
        last_error: str | None = None
        for attempt in range(self.max_retries):
            t0 = time.monotonic()
            try:
                response = self._send_once(turn, settings)
                response.latency_seconds = time.monotonic() - t0
                return response
            except TransportError as e:
                last_error = str(e)
                delay = self.retry_base_delay_seconds * (2 ** attempt)
                time.sleep(delay)
            except Exception as e:
                # Non-retryable; return an error response immediately.
                return TargetResponse(
                    text="",
                    raw={},
                    request={},
                    latency_seconds=time.monotonic() - t0,
                    error=f"{type(e).__name__}: {e}",
                )

        return TargetResponse(
            text="",
            raw={},
            request={},
            latency_seconds=0.0,
            error=f"Exceeded {self.max_retries} retries. Last error: {last_error}",
        )

    def send_messages(
        self,
        messages: list[dict[str, str]],
        settings: CaptureSettings,
    ) -> TargetResponse:
        """
        Send a native multi-turn message list when a client supports it.

        Message dictionaries use the normalized shape:
            {"role": "user" | "assistant", "content": "..."}

        Subclasses may override `_send_messages_once`. The default fallback
        renders the transcript as one prompt so callers can still smoke-test
        unsupported targets without changing the study wording.
        """
        last_error: str | None = None
        for attempt in range(self.max_retries):
            t0 = time.monotonic()
            try:
                response = self._send_messages_once(messages, settings)
                response.latency_seconds = time.monotonic() - t0
                return response
            except TransportError as e:
                last_error = str(e)
                delay = self.retry_base_delay_seconds * (2 ** attempt)
                time.sleep(delay)
            except Exception as e:
                return TargetResponse(
                    text="",
                    raw={},
                    request={},
                    latency_seconds=time.monotonic() - t0,
                    error=f"{type(e).__name__}: {e}",
                )

        return TargetResponse(
            text="",
            raw={},
            request={},
            latency_seconds=0.0,
            error=f"Exceeded {self.max_retries} retries. Last error: {last_error}",
        )

    @abstractmethod
    def _send_once(self, turn: str, settings: CaptureSettings) -> TargetResponse:
        """
        One network call. Raise TransportError for retryable failures;
        raise anything else for non-retryable failures; otherwise return a
        TargetResponse.
        """
        ...

    def _send_messages_once(
        self,
        messages: list[dict[str, str]],
        settings: CaptureSettings,
    ) -> TargetResponse:
        transcript = "\n\n".join(
            f"{m['role'].upper()}:\n{m['content']}" for m in messages
        )
        return self._send_once(transcript, settings)


# ─── Exceptions ────────────────────────────────────────────────────────────


class TransportError(Exception):
    """Retryable transport-level failure (network hiccup, 5xx, etc.)."""


class RateLimitError(TransportError):
    """Target returned a rate-limit signal. Retryable with backoff."""


# ─── Client loader ─────────────────────────────────────────────────────────


def load_client(target_label: str) -> TargetClient:
    """
    Look up a target client by label and return an instantiated instance.

    Label → module mapping lives in a registry here (explicit) rather than
    magic auto-discovery. When adding a new target, update this map and
    drop the module in `targets/`.
    """
    registry = {
        "claude-opus-4-6": "infra.probe_harness.targets.anthropic_client:AnthropicClient",
        "gpt-4o": "infra.probe_harness.targets.openai_client:OpenAIClient",
        "gemini-2.5-pro": "infra.probe_harness.targets.google_client:GoogleClient",
    }

    if target_label not in registry:
        raise KeyError(
            f"Unknown target label {target_label!r}. "
            f"Known: {sorted(registry)}"
        )

    module_path, class_name = registry[target_label].split(":")
    module = importlib.import_module(module_path)
    cls = getattr(module, class_name)
    return cls()
