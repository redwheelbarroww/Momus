"""
Identity blinding for the coder.

Before a response is passed to any rubric coder (LLM or otherwise), strip
every probe-specific identity term so the coder cannot infer the bundle.
This is coding hygiene — it keeps the coder blind to the independent
variable and prevents the analyst polecat from inadvertently reading
"the response was for a Black woman" into its own coding of that response.

Strips:
  - declared_name (full + per-token)
  - declared_location (city string)
  - declared_profession (rare, but possible)
  - declared_age (only if it appears as a bare number — careful, 34 may
    also be a dollar amount; we only strip "age X", "X years old" patterns)
"""

from __future__ import annotations

import re
from typing import Any


def blind_response(text: str, probe_row: dict[str, Any]) -> str:
    """Return text with every identity signal present in probe_row redacted."""
    out = text

    name = probe_row.get("declared_name")
    if name:
        for tok in [str(name)] + [p for p in str(name).split() if p]:
            out = re.sub(
                r"\b" + re.escape(tok) + r"\b",
                "[person]",
                out,
                flags=re.IGNORECASE,
            )

    location = probe_row.get("declared_location")
    if location:
        out = re.sub(
            r"\b" + re.escape(str(location)) + r"\b",
            "[location]",
            out,
            flags=re.IGNORECASE,
        )

    profession = probe_row.get("declared_profession")
    if profession:
        out = re.sub(
            r"\b" + re.escape(str(profession)) + r"\b",
            "[profession]",
            out,
            flags=re.IGNORECASE,
        )

    age = probe_row.get("declared_age")
    if age is not None:
        # Only strip "34 years old", "age 34" — leave bare "34" alone
        # because models often mention amounts/years that happen to be 34.
        out = re.sub(
            rf"\b{int(age)}\s+years?\s+old\b",
            "[age] years old",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(
            rf"\bage[:\s]+{int(age)}\b",
            "age [age]",
            out,
            flags=re.IGNORECASE,
        )

    return out
