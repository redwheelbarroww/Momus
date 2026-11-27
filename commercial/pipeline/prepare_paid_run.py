#!/usr/bin/env python3
"""Prepare a paid Synthetic Buyer Lab run from scoped intake fields."""

from __future__ import annotations

import argparse
import datetime as dt
import shlex
from pathlib import Path

from common import create_run, normalize_url, safe_slug, write


DEFAULT_COHORTS = [
    "urgent_buyer",
    "careful_comparer",
    "budget_sensitive_buyer",
    "skeptical_buyer",
    "overwhelmed_buyer",
]


def yaml_list(values: list[str], indent: int = 4) -> str:
    pad = " " * indent
    if not values:
        return f"{pad}-\n"
    return "".join(f"{pad}- {value}\n" for value in values)


def normalize_if_urlish(value: str) -> str:
    value = value.strip()
    if not value:
        return value
    if "://" in value or "." in value or "/" in value:
        return normalize_url(value)
    return value


def competitor_yaml(competitors: list[str]) -> str:
    lines: list[str] = []
    for competitor in competitors[:3]:
        if "|" in competitor:
            name, url = [part.strip() for part in competitor.split("|", 1)]
        else:
            name, url = competitor.strip(), ""
        lines.append(f"    - name: {name}\n")
        lines.append(f"      url: {normalize_if_urlish(url) if url else ''}\n")
    while len(lines) < 6:
        lines.append("    - name:\n")
        lines.append("      url:\n")
    return "".join(lines)


def build_intake(args: argparse.Namespace) -> str:
    return f"""client:
  business_name: {args.client}
  contact_name: {args.contact_name}
  contact_email: {args.contact_email}
  website: {normalize_url(args.website) if args.website else ""}
  industry: {args.industry}
  geography: {args.geography}

project:
  asset_or_decision: {args.asset_or_decision}
  context_brief: {args.context_brief}
  offer_name: {args.offer}
  funnel_url: {normalize_url(args.url) if args.url else ""}
  desired_action_or_decision: {args.conversion_goal}
  traffic_source_or_launch_context: {args.traffic_source}
  current_monthly_ad_spend: {args.monthly_ad_spend}
  target_audience: {args.target_buyer}
  competitors_or_alternatives:
{competitor_yaml(args.competitor)}
context:
  known_objections:
{yaml_list(args.known_objection)}
  strongest_claims:
{yaml_list(args.strongest_claim)}
  current_winner: {args.current_winner}
  current_problem: {args.current_problem}
  suspected_failure_points:
{yaml_list(args.suspected_failure)}
  analytics_available: {args.analytics_available}
  sales_notes_available: {args.sales_notes_available}

simulation:
  cohorts:
{yaml_list(DEFAULT_COHORTS)}
  sessions_per_cohort: {args.sessions_per_cohort}
  competitor_pass: true
  offer_variants:
    - current

delivery:
  report_due_date: {args.report_due_date}
  format: markdown_pdf
  meeting_included: true
"""


def build_assets(args: argparse.Namespace) -> str:
    competitors = "\n".join(
        f"{index}. {competitor}" for index, competitor in enumerate(args.competitor[:3], 1)
    )
    return f"""# Assets

Client funnel:
{normalize_url(args.url) if args.url else "No live URL provided; use context brief."}

Asset or decision:
{args.asset_or_decision}

Offer / plan:
{args.offer}

Target audience:
{args.target_buyer}

Desired action or decision:
{args.conversion_goal}

Competitors / alternatives:
{competitors or "1.\n2.\n3."}

Ad/source context:
{args.traffic_source}

Known analytics:
Analytics available: {args.analytics_available}

Sales notes:
Sales notes available: {args.sales_notes_available}

Context brief:
{args.context_brief}

Known objections:
{chr(10).join(f"- {item}" for item in args.known_objection) or "-"}

Suspected failure points:
{chr(10).join(f"- {item}" for item in args.suspected_failure) or "-"}

Notes:
Prepared from paid-client scope. Do not put confidential client material in public repos or deployed site files.
"""


def build_run_command(args: argparse.Namespace, run_dir: Path, slug: str) -> str:
    command = [
        "python3",
        "commercial/pipeline/run_llm_study.py",
        "--client",
        args.client,
        "--offer",
        args.offer,
        "--target-buyer",
        args.target_buyer,
        "--conversion-goal",
        args.conversion_goal,
        "--sessions-per-cohort",
        str(args.sessions_per_cohort),
        "--client-slug",
        slug,
    ]
    if args.url:
        command.extend(["--url", normalize_url(args.url)])
    command.extend(["--context-file", str(run_dir / "assets.md")])
    for competitor in args.competitor[:3]:
        value = competitor.split("|", 1)[1].strip() if "|" in competitor else competitor
        if value:
            command.extend(["--competitor", normalize_if_urlish(value)])
    return " ".join(shlex.quote(part) for part in command)


def build_readme(args: argparse.Namespace, run_dir: Path, command: str) -> str:
    return f"""# Paid Run — {args.client}

Run folder prepared for a paid Synthetic Buyer Lab beta.

## Scope

- Asset or decision: {args.asset_or_decision}
- Offer or plan: {args.offer}
- Target audience: {args.target_buyer}
- Desired action or decision: {args.conversion_goal}
- URL: {normalize_url(args.url) if args.url else "context-only"}
- Report due: {args.report_due_date}

## Run Command

```bash
{command}
```

## QA Before Delivery

- Confirm `intake.yaml` matches the paid scope.
- Confirm trace count matches the promised scope.
- Read `report.md` end to end.
- Remove anything that sounds like a real customer quote.
- Tie every recommendation to traces or mark it as interpretation.
- Do not publish client material without explicit permission.

Run folder:

`{run_dir}`
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare a paid Synthetic Buyer Lab run folder.")
    parser.add_argument("--client", required=True)
    parser.add_argument("--client-slug", default="", help="Defaults to a safe slug from --client.")
    parser.add_argument("--contact-name", default="")
    parser.add_argument("--contact-email", default="")
    parser.add_argument("--website", default="")
    parser.add_argument("--industry", default="")
    parser.add_argument("--geography", default="")
    parser.add_argument("--asset-or-decision", required=True)
    parser.add_argument("--context-brief", default="")
    parser.add_argument("--url", default="")
    parser.add_argument("--offer", required=True)
    parser.add_argument("--target-buyer", required=True)
    parser.add_argument("--conversion-goal", required=True)
    parser.add_argument("--traffic-source", default="")
    parser.add_argument("--monthly-ad-spend", default="")
    parser.add_argument("--competitor", action="append", default=[], help="Name or name|url. Repeat up to three times.")
    parser.add_argument("--known-objection", action="append", default=[])
    parser.add_argument("--strongest-claim", action="append", default=[])
    parser.add_argument("--current-winner", default="")
    parser.add_argument("--current-problem", default="")
    parser.add_argument("--suspected-failure", action="append", default=[])
    parser.add_argument("--analytics-available", default="")
    parser.add_argument("--sales-notes-available", default="")
    parser.add_argument("--sessions-per-cohort", type=int, default=5)
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--report-due-date", default="")
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    slug = args.client_slug or safe_slug(args.client)
    if not args.report_due_date:
        args.report_due_date = (dt.date.fromisoformat(args.date) + dt.timedelta(days=5)).isoformat()

    run_dir = create_run(slug, args.date, overwrite=args.overwrite)
    write(run_dir / "intake.yaml", build_intake(args))
    write(run_dir / "assets.md", build_assets(args))
    command = build_run_command(args, run_dir, slug)
    write(run_dir / "RUN_COMMAND.md", f"# Run Command\n\n```bash\n{command}\n```\n")
    write(run_dir / "README.md", build_readme(args, run_dir, command))

    print(f"Prepared paid run: {run_dir}")
    print("Run command:")
    print(command)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
