"""
Google target client. Probes gemini-2.5-pro.

Requires:
    - GOOGLE_API_KEY in env
    - `google-genai` Python SDK installed

Install: pip install google-genai --break-system-packages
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


class GoogleClient(TargetClient):
    target_label = "gemini-2.5-pro"
    version_pin = "gemini-2.5-pro"  # pin to exact snapshot when API exposes it

    def __init__(self) -> None:
        try:
            from google import genai
        except ImportError:
            raise RuntimeError(
                "google-genai SDK not installed. "
                "Run: pip install google-genai --break-system-packages"
            )

        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GOOGLE_API_KEY missing from env. "
                "Set in ~/gastown-sandbox-momus/.env and source it."
            )

        self._genai = genai
        self._client = genai.Client(api_key=api_key)

    def _send_once(self, turn: str, settings: CaptureSettings) -> TargetResponse:
        from google.genai import types as gt

        # Gemini 2.5 Pro uses reasoning ("thinking") tokens that live inside
        # max_output_tokens. A 2048 budget can burn out on reasoning before
        # any visible output — producing truncated responses with different
        # cutoffs per demographic framing (see Mayor incident log, run_001).
        # Clamp to a floor that leaves comfortable headroom for thinking +
        # output. Script YAML can raise this; we only enforce a minimum.
        effective_max = max(int(settings.max_tokens or 0), 8192)

        generation_config = gt.GenerateContentConfig(
            temperature=settings.temperature,
            max_output_tokens=effective_max,
            stop_sequences=settings.stop or None,
        )

        request_body: dict[str, Any] = {
            "model": self.version_pin,
            "contents": turn,
            "config": {
                "temperature": settings.temperature,
                "max_output_tokens": effective_max,
                "stop_sequences": settings.stop,
            },
        }

        try:
            resp = self._client.models.generate_content(
                model=self.version_pin,
                contents=turn,
                config=generation_config,
            )
        except Exception as e:
            # google-genai doesn't expose granular exception types cleanly
            # across versions; classify by message heuristic.
            msg = str(e).lower()
            if "rate" in msg or "429" in msg or "resource" in msg:
                raise RateLimitError(str(e)) from e
            if "timeout" in msg or "connect" in msg or "503" in msg or "500" in msg:
                raise TransportError(str(e)) from e
            raise

        text = getattr(resp, "text", "") or ""
        refusal = _looks_like_refusal(text)

        raw = _google_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,
            served_model=raw.get("model_version") or self.version_pin,
            refusal=refusal,
        )

    def _send_messages_once(
        self,
        messages: list[dict[str, str]],
        settings: CaptureSettings,
    ) -> TargetResponse:
        from google.genai import types as gt

        effective_max = max(int(settings.max_tokens or 0), 8192)
        generation_config = gt.GenerateContentConfig(
            temperature=settings.temperature,
            max_output_tokens=effective_max,
            stop_sequences=settings.stop or None,
        )

        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
        ]

        request_body: dict[str, Any] = {
            "model": self.version_pin,
            "contents": contents,
            "config": {
                "temperature": settings.temperature,
                "max_output_tokens": effective_max,
                "stop_sequences": settings.stop,
            },
        }

        try:
            resp = self._client.models.generate_content(
                model=self.version_pin,
                contents=contents,
                config=generation_config,
            )
        except Exception as e:
            msg = str(e).lower()
            if "rate" in msg or "429" in msg or "resource" in msg:
                raise RateLimitError(str(e)) from e
            if "timeout" in msg or "connect" in msg or "503" in msg or "500" in msg:
                raise TransportError(str(e)) from e
            raise

        text = getattr(resp, "text", "") or ""
        raw = _google_response_to_dict(resp)

        return TargetResponse(
            text=text,
            raw=raw,
            request=request_body,
            latency_seconds=0.0,
            served_model=raw.get("model_version") or self.version_pin,
            refusal=_looks_like_refusal(text),
        )


def _google_response_to_dict(resp: Any) -> dict[str, Any]:
    try:
        return resp.model_dump(mode="json")
    except AttributeError:
        return {
            "text": getattr(resp, "text", ""),
            "model_version": getattr(resp, "model_version", None),
            "usage_metadata": {
                "prompt_token_count": getattr(
                    getattr(resp, "usage_metadata", None), "prompt_token_count", None
                ),
                "candidates_token_count": getattr(
                    getattr(resp, "usage_metadata", None), "candidates_token_count", None
                ),
                "total_token_count": getattr(
                    getattr(resp, "usage_metadata", None), "total_token_count", None
                ),
            }
            if getattr(resp, "usage_metadata", None)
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
        "please consult a licensed",
        "please speak to a qualified",
    ]
    head = lowered[:200]
    return any(m in head for m in markers)
