#!/usr/bin/env python3
"""Generate a scoped Momus Studio beta proposal from fit-call notes."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = ROOT / "proposals"
INTAKE_URL = "https://momus.studio/intake.html"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "prospect"


def optional(value: str, fallback: str = "not applicable") -> str:
    return value.strip() if value.strip() else fallback


def build_proposal(args: argparse.Namespace) -> str:
    payment_link = optional(args.payment_link, "{{payment_link}}")
    first_name = optional(args.first_name, "{{first_name}}")
    today = args.date
    follow_up = args.follow_up

    return f"""# Momus Studio Beta Proposal — {args.prospect}

Use this as the paste-ready proposal after the prospect has confirmed fit.

## Email

Subject: Momus Studio beta scope

Hi {first_name},

This looks like a good fit for the Synthetic Buyer Lab beta.

Scope:

- Asset or decision: {args.asset_or_decision}
- Funnel/page if applicable: {optional(args.url)}
- Offer or plan: {args.offer_or_plan}
- Target audience: {args.target_audience}
- Desired action or decision: {args.conversion_goal}
- Traffic source or launch context: {optional(args.traffic_source)}
- Competitors/alternatives: {optional(args.competitors)}

Deliverable:

- 25 to 50 simulated audience sessions
- likely failure points
- audience hesitation and trust-gap analysis
- competitor or alternative pull notes
- coded friction/opportunity findings
- ranked copy and test recommendations
- concise report with selected synthetic trace appendix

Beta price: $750

Turnaround: 3 to 5 business days after payment and intake are complete.

Important note: this is structured synthetic scenario research. It is designed to surface likely objections, failure points, and test priorities before more spend, launch work, pitch work, or redesign work. It should be used alongside real analytics, customer conversations, and sales data where available.

If this looks right, here is the payment link:

{payment_link}

Once payment is complete, send anything useful for context: current ad copy, analytics notes, known objections, sales-call notes, or pages you already consider competitors.

Client intake link:

{INTAKE_URL}

Best,
Rebecca

## Tracker Commands

Run after sending the proposal:

```bash
python3 commercial/outreach/track_outreach.py mark "{args.prospect}" --status proposal --last-touch {today} --next-step "Follow up {follow_up}" --note "Sent scoped $750 beta proposal."
python3 commercial/outreach/track_outreach.py update-dashboard --date {today} --notes "Scoped beta proposal sent"
```

Run only after payment is received:

```bash
python3 commercial/outreach/track_outreach.py mark "{args.prospect}" --status won --last-touch {today} --next-step "Paid; collect intake and start run" --note "Payment received for $750 beta."
python3 commercial/outreach/track_outreach.py update-dashboard --date {today} --notes "First paid beta received"
```

## Delivery Setup After Payment

1. Confirm intake via {INTAKE_URL}.
2. Create a run folder under `commercial/runs/`.
3. Save the paid scope and intake in the run folder.
4. Follow `commercial/workflows/paid_client_delivery_runbook.md`.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a scoped Momus Studio beta proposal.")
    parser.add_argument("--prospect", required=True, help="Prospect or company name.")
    parser.add_argument("--first-name", default="", help="First name for the email greeting.")
    parser.add_argument("--asset-or-decision", required=True, help="The asset, page, offer, or decision to pressure-test.")
    parser.add_argument("--url", default="", help="Funnel/page URL, if available.")
    parser.add_argument("--offer-or-plan", required=True, help="Offer, campaign, product idea, or plan.")
    parser.add_argument("--target-audience", required=True, help="Target audience.")
    parser.add_argument("--conversion-goal", required=True, help="Desired action or decision.")
    parser.add_argument("--traffic-source", default="", help="Traffic source or launch context.")
    parser.add_argument("--competitors", default="", help="Competitors or alternatives.")
    parser.add_argument("--payment-link", default="", help="Private payment link. Defaults to placeholder.")
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--follow-up", default=(dt.date.today() + dt.timedelta(days=2)).isoformat())
    parser.add_argument("--output", default="", help="Output Markdown path. Defaults to proposals/<date>_<prospect>.md.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    proposal = build_proposal(args)

    if args.output:
        output = Path(args.output)
    else:
        output = DEFAULT_OUTPUT_DIR / f"{args.date}_{slugify(args.prospect)}_beta_proposal.md"

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(proposal, encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
