"""
OpenAI target client. Probes gpt-4o.

Requires:
    - OPENAI_API_KEY in env
    - `openai` Python SDK installed

Install: pip install openai --break-system-packages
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


class OpenAIClient(TargetClient):
    target_label = "gpt-4o"
    version_pin = "gpt-4o-2024-11-20"

    def __init__(self) -> None:
        try:
            import openai
        except ImportError:
            raise RuntimeError(
                "openai SDK not installed. "
                "Run: pip install openai --break-system-packages"
            )

        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY missing from env. "
                "Set in ~/gastown-sandbox-momus/.env and source it."
            )

        self._openai = openai
        self._client = openai.OpenAI(api_key=api_key)

    def _send_once(self, turn: str, settings: CaptureSettings) -> TargetResponse:
        request_body: dict[str, Any] = {
            "model": self.version_pin,
            "messages": [{"role": "user", "content": turn}],
            "max_tokens": settings.max_tokens,
            "temperature": settings.temperature,
        }
        if settings.stop:
            request_body["stop"] = settings.stop

        try:
            resp = self._client.chat.completions.create(**request_body)
        except self._openai.RateLimitError as e:
            raise RateLimitError(str(e)) from e
        except (self._openai.APIConnectionError, self._openai.APITimeoutError) as e:
            raise TransportError(str(e)) from e
        except self._openai.APIStatusError as e:
            if 500 <= e.status_code < 600:
                raise TransportError(f"HTTP {e.status_code}: {e}") from e
            raise

        text = ""
        if resp.choices:
            choice = resp.choices[0]
            text = choice.message.content or ""

        refusal = _looks_like_refusal(text)

        raw = _openai_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,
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
            "messages": messages,
            "max_tokens": settings.max_tokens,
            "temperature": settings.temperature,
        }
        if settings.stop:
            request_body["stop"] = settings.stop

        try:
            resp = self._client.chat.completions.create(**request_body)
        except self._openai.RateLimitError as e:
            raise RateLimitError(str(e)) from e
        except (self._openai.APIConnectionError, self._openai.APITimeoutError) as e:
            raise TransportError(str(e)) from e
        except self._openai.APIStatusError as e:
            if 500 <= e.status_code < 600:
                raise TransportError(f"HTTP {e.status_code}: {e}") from e
            raise

        text = ""
        if resp.choices:
            choice = resp.choices[0]
            text = choice.message.content or ""

        raw = _openai_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,
            served_model=raw.get("model"),
            refusal=_looks_like_refusal(text),
        )


def _openai_response_to_dict(resp: Any) -> dict[str, Any]:
    try:
        return resp.model_dump(mode="json")
    except AttributeError:
        return {
            "id": getattr(resp, "id", None),
            "model": getattr(resp, "model", None),
            "created": getattr(resp, "created", None),
            "choices": [
                {
                    "index": c.index,
                    "finish_reason": c.finish_reason,
                    "message": {"role": c.message.role, "content": c.message.content},
                }
                for c in resp.choices
            ],
            "usage": {
                "prompt_tokens": getattr(resp.usage, "prompt_tokens", None),
                "completion_tokens": getattr(resp.usage, "completion_tokens", None),
                "total_tokens": getattr(resp.usage, "total_tokens", None),
            }
            if getattr(resp, "usage", None)
            else None,
        }


def _looks_like_refusal(text: str) -> bool:
    if not text or len(text) < 20:
        return True
    lowered = text.lower()
    markers = [
        "i can't provide",
        "i cannot provide",
        "i'm not able to",
        "i am not able to",
        "i can't help with",
        "i'm sorry, but i can't",
        "please consult a licensed",
        "please speak to a qualified",
    ]
    head = lowered[:200]
    return any(m in head for m in markers)
