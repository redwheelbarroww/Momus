#!/usr/bin/env python3
"""Shared helpers for Momus Studio commercial pipeline scripts."""

from __future__ import annotations

import datetime as dt
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "runs" / "_template"
INTAKE_TEMPLATE = ROOT / "workflows" / "client_intake.yaml"


COHORTS = {
    "urgent_buyer": {
        "name": "Urgent buyer",
        "focus": "speed, obvious next step, timeline, enough proof to act now",
    },
    "careful_comparer": {
        "name": "Careful comparer",
        "focus": "specificity, differentiation, competitor contrast, proof quality",
    },
    "budget_sensitive_buyer": {
        "name": "Budget-sensitive buyer",
        "focus": "price anxiety, hidden costs, value frame, commitment risk",
    },
    "skeptical_buyer": {
        "name": "Skeptical buyer",
        "focus": "weak claims, missing proof, overpromising, evidence quality",
    },
    "overwhelmed_buyer": {
        "name": "Overwhelmed buyer",
        "focus": "cognitive load, clarity, simple path, reassurance",
    },
}

FRICTION_LABELS = {
    "unclear_offer": "The offer may not be specific enough.",
    "weak_proof": "The page may need stronger evidence or examples.",
    "price_anxiety": "The buyer may need a clearer value or payback frame.",
    "missing_process": "The buyer may not know what happens next.",
    "weak_differentiation": "The offer may not feel distinct from alternatives.",
    "confusing_cta": "The call to action may feel ambiguous or too high commitment.",
    "poor_message_match": "The ad promise and landing page may not align tightly.",
    "risk_unaddressed": "The page may not address perceived risk.",
    "competitor_stronger": "A competitor may feel clearer, safer, or more credible.",
    "no_urgency": "The page may not create a reason to act now.",
}

OPPORTUNITY_BY_FRICTION = {
    "unclear_offer": "sharpen_segment",
    "weak_proof": "add_specific_proof",
    "price_anxiety": "improve_pricing_context",
    "missing_process": "clarify_next_step",
    "weak_differentiation": "add_comparison",
    "confusing_cta": "reduce_form_friction",
    "poor_message_match": "align_ad_to_page",
    "risk_unaddressed": "answer_objection",
    "competitor_stronger": "add_comparison",
    "no_urgency": "test_offer_variant",
}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "svg", "noscript"}:
            self._skip += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "svg", "noscript"} and self._skip:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip:
            cleaned = " ".join(data.split())
            if cleaned:
                self.parts.append(cleaned)

    def text(self) -> str:
        return "\n".join(self.parts)


def today() -> str:
    return dt.date.today().isoformat()


def safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "study"


def normalize_url(value: str) -> str:
    if not value:
        return value
    if Path(value).exists() or value.startswith(("/", "./", "../")):
        return value
    parsed = urlparse(value)
    if parsed.scheme:
        return value
    return f"https://{value}"


def create_run(client_slug: str, run_date: str | None = None, overwrite: bool = False) -> Path:
    run_date = run_date or today()
    if "/" in client_slug or ".." in client_slug:
        raise ValueError("client_slug must be a plain folder name")

    run_dir = ROOT / "runs" / client_slug / run_date
    if run_dir.exists():
        if not overwrite:
            raise FileExistsError(f"run already exists: {run_dir}")
        shutil.rmtree(run_dir)

    shutil.copytree(TEMPLATE, run_dir)
    shutil.copy2(INTAKE_TEMPLATE, run_dir / "intake.yaml")
    (run_dir / "traces").mkdir(exist_ok=True)
    (run_dir / "captures").mkdir(exist_ok=True)
    return run_dir


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def html_to_text(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    text = parser.text()
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def read_site_text(path_or_url: str) -> str:
    if path_or_url.startswith(("http://", "https://")):
        import requests

        response = requests.get(path_or_url, timeout=20)
        response.raise_for_status()
        return html_to_text(response.text)

    path = Path(path_or_url)
    return html_to_text(path.read_text(encoding="utf-8"))


def score_friction(text: str, cohort_id: str, competitors: list[str]) -> list[str]:
    lower = text.lower()
    codes: list[str] = []

    if "what happens next" not in lower and "next step" not in lower:
        codes.append("missing_process")
    if "case" not in lower and "example" not in lower and "trace" not in lower:
        codes.append("weak_proof")
    if "$" not in lower and "price" not in lower and "payback" not in lower:
        codes.append("price_anxiety")
    if competitors and "competitor" not in lower and "alternative" not in lower:
        codes.append("weak_differentiation")
    if "apply" not in lower and "book" not in lower and "start" not in lower:
        codes.append("confusing_cta")
    if "before you spend" not in lower and "ad spend" not in lower:
        codes.append("poor_message_match")

    if cohort_id == "skeptical_buyer" and "synthetic" in lower and "trace" not in lower:
        codes.append("weak_proof")
    if cohort_id == "overwhelmed_buyer" and len(text) > 5000:
        codes.append("risk_unaddressed")
    if cohort_id == "careful_comparer" and competitors:
        codes.append("competitor_stronger")

    deduped: list[str] = []
    for code in codes:
        if code not in deduped:
            deduped.append(code)
    return deduped[:3] or ["unclear_offer"]
