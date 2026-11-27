#!/usr/bin/env python3
"""Run an LLM-backed Synthetic Buyer Lab study.

This is the first production-shaped runner: it captures the reviewed page,
runs cohort prompts through an LLM provider, saves raw traces, codes findings,
and assembles a report. It keeps the same run-folder contract as the local
structured runner.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
from pathlib import Path

from common import (
    COHORTS,
    FRICTION_LABELS,
    OPPORTUNITY_BY_FRICTION,
    create_run,
    normalize_url,
    read_site_text,
    safe_slug,
    score_friction,
    write,
)

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT.parent / ".env"


SYSTEM_PROMPT = """You are a synthetic buyer research agent for Momus Studio.
You are not a real customer. Model a plausible buyer decision path for the
specified cohort. Be concrete, skeptical, and useful. Do not invent facts not
visible in the page context. Label uncertainty clearly. Return valid JSON only.
"""


def load_env() -> None:
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key, value.strip().strip('"').strip("'"))


def llm_call(provider: str, model: str, prompt: str) -> str:
    if provider == "openai":
        from openai import OpenAI

        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or "{}"

    if provider == "anthropic":
        import anthropic

        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        response = client.messages.create(
            model=model,
            max_tokens=1800,
            temperature=0.4,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if getattr(block, "type", None) == "text")

    raise ValueError(f"Unsupported provider: {provider}")


def choose_provider(provider: str) -> tuple[str, str]:
    load_env()
    if provider == "auto":
        if os.environ.get("OPENAI_API_KEY"):
            return "openai", os.environ.get("MOMUS_OPENAI_MODEL", "gpt-4o-mini")
        if os.environ.get("ANTHROPIC_API_KEY"):
            return "anthropic", os.environ.get("MOMUS_ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
        raise RuntimeError("No OPENAI_API_KEY or ANTHROPIC_API_KEY found. Add one to .env or environment.")
    if provider == "openai":
        return provider, os.environ.get("MOMUS_OPENAI_MODEL", "gpt-4o-mini")
    if provider == "anthropic":
        return provider, os.environ.get("MOMUS_ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
    raise ValueError(provider)


def build_prompt(
    cohort_id: str,
    session_number: int,
    decision_context: str,
    offer: str,
    target_buyer: str,
    conversion_goal: str,
    competitors: list[str],
) -> str:
    cohort = COHORTS[cohort_id]
    context = decision_context[:12000]
    return f"""Run one synthetic buyer trace.

Cohort: {cohort['name']}
Cohort focus: {cohort['focus']}
Session number: {session_number}
Offer: {offer}
Target buyer: {target_buyer}
Conversion goal: {conversion_goal}
Competitors or alternatives: {', '.join(competitors) if competitors else 'not provided'}

Decision context:
---
{context}
---

Return JSON with these exact keys:
- decision
- what_i_understood
- what_i_did_not_understand
- trust_signals
- objections
- competitor_pull
- what_would_change_my_mind
- friction_codes: array using only these values: {', '.join(FRICTION_LABELS)}
- opportunity_codes: array using only these values: {', '.join(sorted(set(OPPORTUNITY_BY_FRICTION.values())))}
- severity: low, medium, or high
"""


def parse_json(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, flags=re.S)
        if match:
            return json.loads(match.group(0))
        raise


def text_value(value: object) -> str:
    if isinstance(value, list):
        return "; ".join(str(item).strip() for item in value if str(item).strip())
    if isinstance(value, dict):
        return "; ".join(f"{key}: {val}" for key, val in value.items())
    return str(value or "").strip()


def normalize_trace(data: dict, cohort_id: str, session_number: int, decision_context: str, competitors: list[str]) -> dict:
    fallback_codes = score_friction(decision_context, cohort_id, competitors)
    friction_codes = data.get("friction_codes") or fallback_codes
    if isinstance(friction_codes, str):
        friction_codes = [friction_codes]
    friction_codes = [code for code in friction_codes if code in FRICTION_LABELS] or fallback_codes
    opportunity_codes = data.get("opportunity_codes") or [OPPORTUNITY_BY_FRICTION[friction_codes[0]]]
    if isinstance(opportunity_codes, str):
        opportunity_codes = [opportunity_codes]
    return {
        "trace_id": f"{cohort_id}_s{session_number:02d}",
        "cohort_id": cohort_id,
        "cohort": COHORTS[cohort_id]["name"],
        "session": session_number,
        "decision": text_value(data.get("decision")),
        "what_i_understood": text_value(data.get("what_i_understood")),
        "what_i_did_not_understand": text_value(data.get("what_i_did_not_understand")),
        "trust_signals": text_value(data.get("trust_signals")),
        "objections": text_value(data.get("objections")),
        "competitor_pull": text_value(data.get("competitor_pull")),
        "what_would_change_my_mind": text_value(data.get("what_would_change_my_mind")),
        "friction_codes": friction_codes,
        "opportunity_codes": opportunity_codes,
        "severity": str(data.get("severity", "medium")).lower(),
    }


def trace_markdown(trace: dict) -> str:
    return f"""# {trace['cohort']} Trace {trace['session']}

## Decision

{trace['decision']}

## What I Understood

{trace['what_i_understood']}

## What I Did Not Understand

{trace['what_i_did_not_understand']}

## Trust Signals

{trace['trust_signals']}

## Objections

{trace['objections']}

## Competitor Pull

{trace['competitor_pull']}

## What Would Change My Mind

{trace['what_would_change_my_mind']}

## Codes

- friction: {', '.join(trace['friction_codes'])}
- opportunity: {', '.join(trace['opportunity_codes'])}
- severity: {trace['severity']}
"""


def top_recommendations(traces: list[dict]) -> list[tuple[str, str, str]]:
    recs: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for trace in traces:
        key = trace["what_would_change_my_mind"]
        if key and key not in seen:
            seen.add(key)
            recs.append((key, trace["objections"], trace["cohort"]))
    return recs[:6]


def write_report(run_dir: Path, client: str, asset_label: str, provider: str, model: str, traces: list[dict]) -> None:
    rec_rows = "\n".join(
        f"| {idx} | {rec} | {why} | {cohort} |"
        for idx, (rec, why, cohort) in enumerate(top_recommendations(traces), 1)
    )
    cohort_rows = "\n".join(
        f"| {trace['cohort']} s{trace['session']} | {', '.join(trace['friction_codes'])} | {trace['severity']} | {trace['decision']} |"
        for trace in traces
    )
    evidence = "\n\n".join(
        f"### {trace['trace_id']}\n\nCohort: {trace['cohort']}  \nExcerpt: {trace['objections']}\n\nRecommendation: {trace['what_would_change_my_mind']}"
        for trace in traces[:5]
    )
    write(
        run_dir / "report.md",
        f"""# Synthetic Buyer Lab Report

Client: {client}  
Asset or decision: {asset_label}  
Study mode: LLM-backed cohort simulation  
Provider/model: {provider} / {model}

## Executive Summary

Synthetic audience cohorts reviewed the decision context and surfaced recurring friction. The strongest patterns are captured below as prioritized recommendations and linked back to saved traces.

## Ranked Action List

| Priority | Recommendation | Evidence | Cohort |
|---|---|---|---|
{rec_rows}

## Cohort Trace Index

| Trace | Friction Codes | Severity | Decision |
|---|---|---|---|
{cohort_rows}

## Evidence Appendix

Synthetic buyer traces are scenario outputs, not real customer quotes.

{evidence}
""",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run an LLM-backed Synthetic Buyer Lab study.")
    parser.add_argument("--client", default="Momus Studio")
    parser.add_argument("--url", default="", help="Funnel, landing page, or source URL. Optional when --context-file is provided.")
    parser.add_argument("--context-file", default="", help="Plain-text or markdown brief for offers, campaigns, product ideas, or plans without a live URL.")
    parser.add_argument("--offer", default="Synthetic Buyer Lab")
    parser.add_argument("--target-buyer", default="agency owners, paid media marketers, and operators with funnels")
    parser.add_argument("--conversion-goal", default="beta audit application")
    parser.add_argument("--competitor", action="append", default=[])
    parser.add_argument("--sessions-per-cohort", type=int, default=1)
    parser.add_argument("--provider", choices=["auto", "openai", "anthropic"], default="auto")
    parser.add_argument("--client-slug")
    parser.add_argument("--date")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    url = normalize_url(args.url)
    if not url and not args.context_file:
        raise SystemExit("Provide --url for a live page or --context-file for an offer/campaign/product idea/plan brief.")
    provider, model = choose_provider(args.provider)
    slug = args.client_slug or safe_slug(args.client + "-llm")
    run_dir = create_run(slug, args.date, overwrite=args.overwrite)
    context_parts: list[str] = []
    if url:
        page_text = read_site_text(url)
        context_parts.append(f"Source URL: {url}\n\n{page_text}")
    if args.context_file:
        context_path = Path(args.context_file)
        context_parts.append(f"Context brief: {context_path}\n\n{context_path.read_text(encoding='utf-8')}")
    decision_context = "\n\n---\n\n".join(context_parts)
    asset_label = url or args.context_file

    write(run_dir / "captures" / "context.txt", decision_context)
    if url:
        write(run_dir / "captures" / "page.txt", page_text)
    write(
        run_dir / "assets.md",
        f"# Assets\n\nAsset or decision:\n\n- {asset_label}\n\nCompetitors or alternatives:\n"
        + "".join(f"\n- {c}" for c in args.competitor)
        + "\n",
    )
    write(run_dir / "run_config.json", json.dumps(vars(args) | {"provider": provider, "model": model}, indent=2) + "\n")

    traces: list[dict] = []
    for cohort_id in COHORTS:
        for session_number in range(1, args.sessions_per_cohort + 1):
            prompt = build_prompt(
                cohort_id,
                session_number,
                decision_context,
                args.offer,
                args.target_buyer,
                args.conversion_goal,
                args.competitor,
            )
            raw = llm_call(provider, model, prompt)
            write(run_dir / "traces" / f"{cohort_id}_s{session_number:02d}.raw.json", raw.strip() + "\n")
            trace = normalize_trace(parse_json(raw), cohort_id, session_number, decision_context, args.competitor)
            traces.append(trace)
            write(run_dir / "traces" / f"{trace['trace_id']}.md", trace_markdown(trace))

    with (run_dir / "coded_findings.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["trace_id", "cohort", "pass", "friction_code", "opportunity_code", "severity", "evidence", "recommendation"],
        )
        writer.writeheader()
        for trace in traces:
            writer.writerow(
                {
                    "trace_id": trace["trace_id"],
                    "cohort": trace["cohort"],
                    "pass": "llm_cohort",
                    "friction_code": ", ".join(trace["friction_codes"]),
                    "opportunity_code": ", ".join(trace["opportunity_codes"]),
                    "severity": trace["severity"],
                    "evidence": trace["objections"],
                    "recommendation": trace["what_would_change_my_mind"],
                }
            )

    write_report(run_dir, args.client, asset_label, provider, model, traces)
    write(run_dir / "summary.md", f"# Summary\n\nLLM study complete.\n\nProvider/model: {provider} / {model}\n\nReport: `{run_dir / 'report.md'}`\n")
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
