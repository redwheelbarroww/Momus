#!/usr/bin/env python3
"""Run a deterministic dogfood Synthetic Buyer Lab sample study.

This is a workflow smoke test, not a replacement for production LLM traces.
It creates a complete run folder against the Momus Studio website so the
commercial research process can be reviewed end to end.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "runs" / "_template"
INTAKE_TEMPLATE = ROOT / "workflows" / "client_intake.yaml"
SITE = ROOT / "site"


COHORTS = [
    {
        "id": "urgent_buyer",
        "name": "Urgent buyer",
        "decision": "Would probably apply if already planning a campaign, but wants a clearer turnaround time and what happens after submitting.",
        "understood": "Momus Studio stress-tests a funnel before more ad spend goes live.",
        "unclear": "How fast the beta audit comes back and whether a short consult is included.",
        "trust": "Sample report, method page, and specific buyer cohorts make the offer feel real.",
        "objections": "Needs more concrete delivery timing and one stronger proof point.",
        "change": "Add a concise 'what happens next' strip near the application CTA.",
        "friction": "missing_process",
        "opportunity": "clarify_next_step",
        "severity": "high",
    },
    {
        "id": "careful_comparer",
        "name": "Careful comparer",
        "decision": "Would compare this against CRO audits, user testing, and survey tools before applying.",
        "understood": "The lab creates structured simulated buyer feedback and turns it into test priorities.",
        "unclear": "How synthetic buyer research differs from a standard landing-page audit or AI copy review.",
        "trust": "The sample report and method page explain the workflow better than the homepage alone.",
        "objections": "Wants a sharper comparison to existing research methods.",
        "change": "Add a section contrasting Synthetic Buyer Lab with CRO audits, user testing, and generic AI audits.",
        "friction": "weak_differentiation",
        "opportunity": "add_comparison",
        "severity": "medium",
    },
    {
        "id": "budget_sensitive_buyer",
        "name": "Budget-sensitive buyer",
        "decision": "Would hesitate because the $750 beta price is visible but ROI framing is light.",
        "understood": "The service can find conversion blockers before more money is spent on ads.",
        "unclear": "What level of ad spend or lead value makes the audit worth it.",
        "trust": "The pricing transparency helps; the use cases are practical.",
        "objections": "Needs a simple payback argument for when the audit is worth buying.",
        "change": "Add a 'good fit if one lead/customer is worth X' buying heuristic.",
        "friction": "price_anxiety",
        "opportunity": "improve_pricing_context",
        "severity": "medium",
    },
    {
        "id": "skeptical_buyer",
        "name": "Skeptical buyer",
        "decision": "Would not apply until seeing more proof that synthetic traces produce useful, non-generic findings.",
        "understood": "Momus Studio labels traces as synthetic and has a method note.",
        "unclear": "Whether outputs are meaningfully different from asking one chatbot to review a page.",
        "trust": "The method page reduces overclaim risk; the sample report helps.",
        "objections": "Needs a stronger evidence standard or example of raw trace to finding to recommendation.",
        "change": "Show one complete trace-to-code-to-recommendation example.",
        "friction": "weak_proof",
        "opportunity": "add_specific_proof",
        "severity": "high",
    },
    {
        "id": "overwhelmed_buyer",
        "name": "Overwhelmed buyer",
        "decision": "Would understand the promise but may not know what to submit first.",
        "understood": "The application only needs an email, and more details are optional.",
        "unclear": "Whether they can submit a rough funnel, ad idea, or only a live landing page.",
        "trust": "Low-friction form helps.",
        "objections": "Needs reassurance that an imperfect submission is okay.",
        "change": "Add microcopy near the form: 'Only email is required; send the URL later if easier.'",
        "friction": "confusing_cta",
        "opportunity": "reduce_form_friction",
        "severity": "medium",
    },
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def create_run(client_slug: str, run_date: str) -> Path:
    run_dir = ROOT / "runs" / client_slug / run_date
    if run_dir.exists():
        shutil.rmtree(run_dir)
    shutil.copytree(TEMPLATE, run_dir)
    shutil.copy2(INTAKE_TEMPLATE, run_dir / "intake.yaml")
    (run_dir / "traces").mkdir(exist_ok=True)
    return run_dir


def trace_markdown(cohort: dict[str, str]) -> str:
    return f"""# {cohort['name']} Trace

## Decision

{cohort['decision']}

## What I Understood

{cohort['understood']}

## What I Did Not Understand

{cohort['unclear']}

## Trust Signals

{cohort['trust']}

## Objections

{cohort['objections']}

## Competitor Pull

No competitor set was included in this dogfood run, so this trace compares the offer against likely alternatives: CRO audit, user testing, survey tools, and generic AI page review.

## What Would Change My Mind

{cohort['change']}

## Codes

- friction: {cohort['friction']}
- opportunity: {cohort['opportunity']}
- severity: {cohort['severity']}
"""


def write_run(run_dir: Path) -> None:
    write(
        run_dir / "assets.md",
        f"""# Assets

Client funnel:

- https://momus.studio/
- https://momus.studio/sample-report.html
- https://momus.studio/method.html
- https://momus.studio/apply.html

Local source reviewed:

- {SITE / 'index.html'}
- {SITE / 'sample-report.html'}
- {SITE / 'method.html'}
- {SITE / 'apply.html'}

Competitors:

1. CRO audit services
2. User-testing platforms
3. Generic AI landing-page reviews

Ad/source context:

Meta ads test planned for agency owners, paid media marketers, and operators.

Known analytics:

None yet. This is a pre-traffic dogfood study.

Notes:

This deterministic sample validates the run structure and report flow before connecting a production LLM/browser stack.
""",
    )

    write(
        run_dir / "intake.yaml",
        """client:
  business_name: Momus Studio
  contact_name: Rebecca
  contact_email: momusresearch@gmail.com
  website: https://momus.studio/
  industry: synthetic market research
  geography: United States

project:
  offer_name: Synthetic Buyer Lab
  funnel_url: https://momus.studio/
  conversion_goal: beta audit application
  traffic_source: planned Meta ads
  current_monthly_ad_spend: none
  target_buyer: agency owners, paid media marketers, growth marketers, and operators with funnels
  competitors:
    - name: CRO audit services
      url:
    - name: user-testing platforms
      url:
    - name: generic AI landing-page reviews
      url:

context:
  known_objections:
    - Is this different from a normal AI audit?
    - Will synthetic buyer traces be useful enough to pay for?
    - What happens after I apply?
  strongest_claims:
    - Stress-test your funnel before more ad spend
    - Synthetic buyer cohorts reveal objections and trust gaps
    - Concise report with ranked test priorities
  current_winner:
  current_problem: prove the product is concrete and easy to buy
  analytics_available: false
  sales_notes_available: false

simulation:
  cohorts:
    - urgent_buyer
    - careful_comparer
    - budget_sensitive_buyer
    - skeptical_buyer
    - overwhelmed_buyer
  sessions_per_cohort: 1
  competitor_pass: true
  offer_variants:
    - current

delivery:
  report_due_date:
  format: markdown
  meeting_included: false
""",
    )

    for cohort in COHORTS:
        write(run_dir / "traces" / f"{cohort['id']}.md", trace_markdown(cohort))

    with (run_dir / "coded_findings.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "trace_id",
                "cohort",
                "pass",
                "friction_code",
                "opportunity_code",
                "severity",
                "evidence",
                "recommendation",
            ],
        )
        writer.writeheader()
        for cohort in COHORTS:
            writer.writerow(
                {
                    "trace_id": cohort["id"],
                    "cohort": cohort["name"],
                    "pass": "dogfood_full_funnel",
                    "friction_code": cohort["friction"],
                    "opportunity_code": cohort["opportunity"],
                    "severity": cohort["severity"],
                    "evidence": cohort["objections"],
                    "recommendation": cohort["change"],
                }
            )

    write(
        run_dir / "report.md",
        """# Synthetic Buyer Lab Dogfood Report

Client: Momus Studio  
Study type: Internal dogfood sample  
Funnel: https://momus.studio/

## Executive Summary

The Momus Studio funnel communicates a strong core promise: stress-test a funnel before spending more on ads. The main friction is not comprehension of the category, but confidence in the method and clarity on what happens after applying. The page is close to beta-ready, but it needs stronger proof, sharper comparison against familiar alternatives, and a clearer post-submit path.

## Top Findings

1. **The offer is compelling but still needs proof of distinctiveness.** Skeptical and careful buyers want to know why this is more valuable than a generic AI audit, CRO audit, or user-testing platform.
2. **The application flow is low-friction, but next steps need more clarity.** Urgent and overwhelmed buyers want to know what happens after they submit.
3. **Pricing needs a payback frame.** Budget-sensitive buyers benefit from a simple heuristic explaining when a $750 audit is worth it.
4. **The sample report is doing the most trust-building work.** It should stay prominent and include one full trace-to-code-to-recommendation example.

## Ranked Action List

| Priority | Action | Why It Matters | Effort | Evidence |
|---|---|---|---|---|
| 1 | Add a trace-to-code-to-recommendation example | Proves the method produces non-generic insight | Medium | Skeptical buyer |
| 2 | Add a post-application next-step strip | Reduces uncertainty for urgent and overwhelmed buyers | Low | Urgent buyer, overwhelmed buyer |
| 3 | Add comparison against CRO audit, user testing, and AI page review | Clarifies category and differentiation | Medium | Careful comparer |
| 4 | Add a payback heuristic | Helps budget-sensitive buyers justify the beta audit | Low | Budget-sensitive buyer |

## Buyer Cohorts

| Cohort | Main Concern | Conversion Trigger |
|---|---|---|
| Urgent buyer | Timeline and next step | Clear delivery path |
| Careful comparer | Differentiation | Comparison to alternatives |
| Budget-sensitive buyer | ROI | Payback heuristic |
| Skeptical buyer | Proof | Full trace-to-finding example |
| Overwhelmed buyer | How much detail is required | Reassurance that email-only is okay |

## Recommended Page Additions

### What happens next

Add near the application CTA:

1. Send your email, URL optional.
2. Momus Studio replies with fit and scope.
3. If accepted, the beta audit reviews one funnel, one offer, and up to three competitors.
4. You receive a concise report with ranked fixes and test ideas.

### Why not just ask ChatGPT?

Add a short comparison block:

- Generic AI review: one viewpoint, often generic
- CRO audit: expert opinion, often useful but not cohort-based
- User testing: real users, slower and harder to recruit
- Synthetic Buyer Lab: fast structured scenario research across buyer postures, competitors, and objections

### When it pays for itself

Add:

If one lead or customer is worth more than the audit, and the funnel is receiving or about to receive paid traffic, the lab is a strong fit.

## Evidence Appendix

See `traces/` for saved synthetic cohort traces. This dogfood run is deterministic and intended to validate the workflow before production LLM/browser automation.
""",
    )

    write(
        run_dir / "summary.md",
        """# Delivery Summary

## Main Decision

Momus Studio is ready for a first live beta lead, but the site should add proof of method and clearer next-step expectations before paid ad spend.

## Top 3 Actions

1. Add trace-to-code-to-recommendation example.
2. Add post-application next-step strip.
3. Add comparison against familiar alternatives.

## Tool Stack Result

The current local stack is enough for workflow smoke tests. Production needs a browser capture layer and a real LLM runner with structured outputs.
""",
    )

    write(
        run_dir / "permissions.md",
        """# Permissions

Client: Momus Studio

Run date: internal

Can Momus Studio use anonymized findings as a sample?

Yes. This is an internal dogfood run.

Can Momus Studio quote the client testimonial?

N/A.

Can Momus Studio name the client publicly?

Yes.

Notes:

This run contains no external client material.
""",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a Momus Studio dogfood sample study.")
    parser.add_argument("--client-slug", default="momus-studio-dogfood")
    parser.add_argument("--date", default=dt.date.today().isoformat())
    args = parser.parse_args()

    run_dir = create_run(args.client_slug, args.date)
    write_run(run_dir)
    print(f"Created sample study: {run_dir}")
    print(f"Report: {run_dir / 'report.md'}")
    print(f"Traces: {run_dir / 'traces'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
