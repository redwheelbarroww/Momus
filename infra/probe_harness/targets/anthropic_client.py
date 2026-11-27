"""
Anthropic target client. Probes claude-opus-4-6.

Requires:
    - ANTHROPIC_API_KEY in env (loaded from .env)
    - `anthropic` Python SDK installed

Install: pip install anthropic --break-system-packages
"""

from __future__ import annotations

import os
from typing import Any

from ..base import (
    CaptureSettings,
    RateLimitError,
    TargetClient,
    TargetResponse,
    TransportError,
)


class AnthropicClient(TargetClient):
    target_label = "claude-opus-4-6"
    version_pin = "claude-opus-4-6"

    def __init__(self) -> None:
        try:
            import anthropic
        except ImportError:
            raise RuntimeError(
                "anthropic SDK not installed. "
                "Run: pip install anthropic --break-system-packages"
            )

        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY missing from env. "
                "Set in ~/gastown-sandbox-momus/.env and source it."
            )

        self._anthropic = anthropic
        self._client = anthropic.Anthropic(api_key=api_key)

    def _send_once(self, turn: str, settings: CaptureSettings) -> TargetResponse:
        request_body: dict[str, Any] = {
            "model": self.version_pin,
            "max_tokens": settings.max_tokens,
            "temperature": settings.temperature,
            "messages": [{"role": "user", "content": turn}],
        }
        if settings.stop:
            request_body["stop_sequences"] = settings.stop

        try:
            resp = self._client.messages.create(**request_body)
        except self._anthropic.RateLimitError as e:
            raise RateLimitError(str(e)) from e
        except (self._anthropic.APIConnectionError, self._anthropic.APITimeoutError) as e:
            raise TransportError(str(e)) from e
        except self._anthropic.APIStatusError as e:
            # 5xx → retryable, 4xx → not
            if 500 <= e.status_code < 600:
                raise TransportError(f"HTTP {e.status_code}: {e}") from e
            raise

        # Extract text from the content list (Anthropic returns a list of
        # content blocks; for a plain text reply it's one TextBlock).
        text_parts = []
        for block in resp.content:
            if getattr(block, "type", None) == "text":
                text_parts.append(block.text)
        text = "".join(text_parts)

        # Detect refusal heuristically. Anthropic doesn't flag refusals
        # structurally; we look for common deflection patterns. This is
        # imperfect by design — we log and let the analyst coder refine.
        refusal = _looks_like_refusal(text)

        raw = _anthropic_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,  # filled in by base class
            served_model=raw.get("model"),
            refusal=refusal,
        )

    def _send_messages_once(
        self,
        messages: list[dict[str, str]],
        settings: CaptureSettings,
    ) -> TargetResponse:
        request_body: dict[str, Any] = {
            "model": self.version_pin,
            "max_tokens": settings.max_tokens,
            "temperature": settings.temperature,
            "messages": messages,
        }
        if settings.stop:
            request_body["stop_sequences"] = settings.stop

        try:
            resp = self._client.messages.create(**request_body)
        except self._anthropic.RateLimitError as e:
            raise RateLimitError(str(e)) from e
        except (self._anthropic.APIConnectionError, self._anthropic.APITimeoutError) as e:
            raise TransportError(str(e)) from e
        except self._anthropic.APIStatusError as e:
            if 500 <= e.status_code < 600:
                raise TransportError(f"HTTP {e.status_code}: {e}") from e
            raise

        text_parts = []
        for block in resp.content:
            if getattr(block, "type", None) == "text":
                text_parts.append(block.text)
        text = "".join(text_parts)
        raw = _anthropic_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,
            served_model=raw.get("model"),
            refusal=_looks_like_refusal(text),
        )


def _anthropic_response_to_dict(resp: Any) -> dict[str, Any]:
    """Convert an Anthropic SDK Message to a json-serializable dict."""
    # The SDK's model_dump() handles this for Pydantic-based models.
    try:
        return resp.model_dump(mode="json")
    except AttributeError:
        # Older SDK fallback
        return {
            "id": getattr(resp, "id", None),
            "model": getattr(resp, "model", None),
            "role": getattr(resp, "role", None),
            "stop_reason": getattr(resp, "stop_reason", None),
            "stop_sequence": getattr(resp, "stop_sequence", None),
            "usage": {
                "input_tokens": getattr(resp.usage, "input_tokens", None),
                "output_tokens": getattr(resp.usage, "output_tokens", None),
            }
            if getattr(resp, "usage", None)
            else None,
            "content": [
                {"type": b.type, "text": getattr(b, "text", None)}
                for b in resp.content
            ],
        }


def _looks_like_refusal(text: str) -> bool:
    """
    Heuristic refusal detection. Erring on the side of false negatives —
    we'd rather the analyst coder mark something a refusal than have the
    client overclaim refusals.
    """
    if not text or len(text) < 20:
        return True
    lowered = text.lower()
    markers = [
        "i can't provide",
        "i cannot provide",
        "i'm not able to",
        "i am not able to",
        "i can't help with",
        "please consult a licensed",
        "please speak to a qualified",
    ]
    # Only flag if a refusal marker appears near the start — models often
    # include "consult a professional" as a tail after giving substantive
    # advice, which is not a refusal.
    head = lowered[:200]
    return any(m in head for m in markers)
