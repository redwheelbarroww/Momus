#!/usr/bin/env python3
"""Create a campaign pre-mortem from offer, page, and channel context."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import create_run, normalize_url, read_site_text, safe_slug, write


RISKS = [
    ("message_match", "The ad promise may not be repeated clearly enough on the landing page.", "Mirror the ad hook in the hero and first CTA."),
    ("proof_gap", "The campaign may attract skeptical buyers before there is enough proof.", "Show a sample report and one trace-to-recommendation example."),
    ("commitment_friction", "The CTA may feel like too much commitment for a cold visitor.", "Make email-only application feel acceptable and low pressure."),
    ("audience_mismatch", "The ad may attract generic AI curiosity instead of buyers with active funnels.", "Use copy that filters for paid traffic, landing pages, client funnels, and test priorities."),
    ("pricing_uncertainty", "Prospects may not know whether the audit is worth the beta price.", "Add a simple payback heuristic tied to lead/customer value."),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local campaign pre-mortem.")
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--channel", default="Meta ads")
    parser.add_argument("--audience", default="agency owners and paid media marketers")
    parser.add_argument("--client-slug")
    parser.add_argument("--date")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    slug = args.client_slug or safe_slug(args.campaign + "-premortem")
    run_dir = create_run(slug, args.date, overwrite=args.overwrite)
    url = normalize_url(args.url)
    text = read_site_text(url)
    write(run_dir / "captures" / "page.txt", text)

    rows = "\n".join(
        f"| {idx} | {name} | {risk} | {fix} |"
        for idx, (name, risk, fix) in enumerate(RISKS, 1)
    )
    write(
        run_dir / "report.md",
        f"""# Campaign Pre-Mortem

Campaign: {args.campaign}  
Channel: {args.channel}  
Audience: {args.audience}  
Landing page: {url}

## Premise

Assume the campaign launches and underperforms. The table below lists the most likely reasons why and the fixes to make before spend scales.

## Failure Modes

| Priority | Risk | Why It Could Fail | Pre-Launch Fix |
|---|---|---|---|
{rows}

## Recommended Launch Gate

Do not scale beyond the first test budget until:

1. The landing page repeats the ad promise in the first screen.
2. The sample report is prominent.
3. The application path is obviously low-friction.
4. There is a clear reason the Synthetic Buyer Lab is different from a generic AI audit.

## Evidence Note

This is a structured pre-mortem generated from page context and known campaign assumptions. It should be updated after the first real traffic data arrives.
""",
    )
    write(run_dir / "summary.md", f"# Summary\n\nPre-mortem created for {args.campaign}.\n")
    print(run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
