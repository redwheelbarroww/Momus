#!/usr/bin/env python3
"""Run a local structured Synthetic Buyer Lab study.

This version is deterministic and dependency-light. It captures the reviewed
page, generates one trace per cohort, codes findings, and assembles a report.
The production LLM runner can replace `score_friction` and trace generation
without changing the run folder contract.
"""

from __future__ import annotations

import argparse
import csv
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


def make_trace(cohort_id: str, text: str, competitors: list[str]) -> dict[str, str]:
    cohort = COHORTS[cohort_id]
    codes = score_friction(text, cohort_id, competitors)
    primary = codes[0]
    recommendation = recommendation_for(primary)
    decision = "Interested, but needs one or two clarifying signals before applying."
    if primary in {"confusing_cta", "missing_process"}:
        decision = "Interested, but would hesitate because the next step is not concrete enough."
    if primary == "weak_proof":
        decision = "Would not apply yet; needs stronger proof that the method creates useful insight."

    return {
        "cohort_id": cohort_id,
        "cohort": cohort["name"],
        "decision": decision,
        "understood": understood_from_text(text),
        "unclear": FRICTION_LABELS[primary],
        "trust": trust_from_text(text),
        "objections": "; ".join(FRICTION_LABELS[code] for code in codes),
        "change": recommendation,
        "friction_codes": ", ".join(codes),
        "opportunity_code": OPPORTUNITY_BY_FRICTION[primary],
        "severity": "high" if primary in {"weak_proof", "missing_process"} else "medium",
    }


def understood_from_text(text: str) -> str:
    lower = text.lower()
    if "synthetic buyer" in lower:
        return "The page sells synthetic buyer research for marketers and funnel teams."
    if "landing" in lower and "competitor" in lower:
        return "The page reviews a landing page, offer, and competitors."
    return "The core offer is present, but the page could make the category easier to grasp."


def trust_from_text(text: str) -> str:
    lower = text.lower()
    signals = []
    if "sample" in lower:
        signals.append("sample report")
    if "method" in lower:
        signals.append("method page")
    if "trace" in lower:
        signals.append("trace language")
    if "privacy" in lower:
        signals.append("privacy note")
    return "Trust signals noticed: " + (", ".join(signals) if signals else "limited explicit proof")


def recommendation_for(code: str) -> str:
    return {
        "missing_process": "Add a short next-step sequence near the CTA.",
        "weak_proof": "Add a trace-to-code-to-recommendation example.",
        "price_anxiety": "Add a simple payback or fit heuristic.",
        "weak_differentiation": "Compare the lab against CRO audits, user testing, and generic AI review.",
        "confusing_cta": "Lower the perceived commitment of the CTA and clarify that email is enough.",
        "poor_message_match": "Mirror the ad promise on the first screen and application page.",
        "risk_unaddressed": "Add a concise reassurance block for uncertain or overwhelmed buyers.",
        "competitor_stronger": "Show where competitor-style alternatives fall short.",
        "no_urgency": "Add a pre-launch or before-more-spend reason to act now.",
        "unclear_offer": "Tighten the offer sentence and who it is for.",
    }[code]


def trace_markdown(trace: dict[str, str]) -> str:
    return f"""# {trace['cohort']} Trace

## Decision

{trace['decision']}

## What I Understood

{trace['understood']}

## What I Did Not Understand

{trace['unclear']}

## Trust Signals

{trace['trust']}

## Objections

{trace['objections']}

## Competitor Pull

The buyer compares this against familiar alternatives: CRO audit, user testing, survey tools, and generic AI landing-page reviews.

## What Would Change My Mind

{trace['change']}

## Codes

- friction: {trace['friction_codes']}
- opportunity: {trace['opportunity_code']}
- severity: {trace['severity']}
"""


def write_report(run_dir: Path, client: str, url: str, traces: list[dict[str, str]]) -> None:
    top = traces[:4]
    rows = "\n".join(
        f"| {idx} | {trace['change']} | {trace['unclear']} | {trace['severity'].title()} | {trace['cohort']} |"
        for idx, trace in enumerate(top, 1)
    )
    cohorts = "\n".join(
        f"| {trace['cohort']} | {trace['objections']} | {trace['change']} |"
        for trace in traces
    )
    write(
        run_dir / "report.md",
        f"""# Synthetic Buyer Lab Report

Client: {client}  
Funnel: {url}  
Study mode: Local structured runner

## Executive Summary

The funnel communicates enough to invite interest, but the simulated buyers need clearer proof, differentiation, and next-step expectations before applying. The strongest immediate opportunity is to make the method more tangible: show how a raw trace becomes a coded finding and then a recommended test.

## Top Findings

1. **Proof of method matters.** Skeptical buyers need to see why this is more than a generic AI page review.
2. **Next steps should be explicit.** Urgent and overwhelmed buyers want to know what happens after submitting.
3. **The buying case needs a payback frame.** Budget-sensitive buyers need to know when the audit is worth it.
4. **Comparison creates clarity.** Careful buyers understand the offer faster when it is contrasted with CRO audits and user testing.

## Ranked Action List

| Priority | Action | Why It Matters | Severity | Evidence |
|---|---|---|---|---|
{rows}

## Buyer Cohorts

| Cohort | Main Concern | Conversion Trigger |
|---|---|---|
{cohorts}

## Evidence Appendix

See `traces/` for saved synthetic cohort traces. These traces are synthetic scenario outputs, not real customer quotes.
""",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a local structured Synthetic Buyer Lab study.")
    parser.add_argument("--client", default="Momus Studio")
    parser.add_argument("--url", default="https://momus.studio/")
    parser.add_argument("--client-slug")
    parser.add_argument("--date")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--competitor", action="append", default=[])
    args = parser.parse_args()

    slug = args.client_slug or safe_slug(args.client)
    url = normalize_url(args.url)
    run_dir = create_run(slug, args.date, overwrite=args.overwrite)
    text = read_site_text(url)

    write(run_dir / "captures" / "page.txt", text)
    write(run_dir / "assets.md", f"# Assets\n\nClient funnel:\n\n- {url}\n\nCompetitors:\n" + "".join(f"\n- {c}" for c in args.competitor) + "\n")

    traces = [make_trace(cohort_id, text, args.competitor) for cohort_id in COHORTS]
    for trace in traces:
        write(run_dir / "traces" / f"{trace['cohort_id']}.md", trace_markdown(trace))

    with (run_dir / "coded_findings.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["trace_id", "cohort", "pass", "friction_code", "opportunity_code", "severity", "evidence", "recommendation"],
        )
        writer.writeheader()
        for trace in traces:
            writer.writerow(
                {
                    "trace_id": trace["cohort_id"],
                    "cohort": trace["cohort"],
                    "pass": "local_structured",
                    "friction_code": trace["friction_codes"],
                    "opportunity_code": trace["opportunity_code"],
                    "severity": trace["severity"],
                    "evidence": trace["objections"],
                    "recommendation": trace["change"],
                }
            )

    write_report(run_dir, args.client, url, traces)
    write(run_dir / "summary.md", f"# Summary\n\nRun created for {args.client}.\n\nReport: `{run_dir / 'report.md'}`\n")
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
