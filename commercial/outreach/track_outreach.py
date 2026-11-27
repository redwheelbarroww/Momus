#!/usr/bin/env python3
"""Update the Momus Studio outreach tracker."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TRACKER = ROOT / "prospecting_sheet.csv"
DASHBOARD = ROOT / "outreach_dashboard.md"

PROSPECT_SCORES = {
    "Clickalu": 10,
    "Major Clicks": 10,
    "AVT Social": 9,
    "Traffic Intensify": 8,
    "GetConversions": 8,
    "MetaMix Agency": 7,
    "Landerly": 7,
}


def add_business_days(start_date: str, days: int) -> str:
    current = dt.date.fromisoformat(start_date)
    remaining = days
    while remaining:
        current += dt.timedelta(days=1)
        if current.weekday() < 5:
            remaining -= 1
    return current.isoformat()


def follow_up_date(args: argparse.Namespace) -> str:
    if getattr(args, "follow_up_date", ""):
        return args.follow_up_date
    return add_business_days(args.date, 2)

WARM_REFERRAL_DRAFT = """Subject: quick Momus referral ask

Hey {{first_name}}, I'm launching Momus Studio: simulated audience pre-mortems for marketers and operators.

The useful phrase is: "know where it will fail before the market tells you."

The first beta is a $750 audit where I pressure-test one landing page, offer, campaign, product idea, or focused plan with simulated audience cohorts. The output is a practical report on likely failure points, objections, trust gaps, comparison pull, and test priorities.

Best fit is an agency, media buyer, founder, or operator with one specific decision they want to pressure-test before spending more time or money.

Can you think of one person I should talk to?"""

COLD_DRAFTS = {
    "Clickalu": """Subject: Outside buyer read before the next CRO test

Hi Clickalu team,

I saw that Clickalu is focused on landing-page CRO for brands spending on ads, with a clear "test, not guess" posture.

I'm launching Momus Studio, a simulated audience pre-mortem studio for marketers and agencies. The first beta is a $750 Synthetic Buyer Lab: one landing page or campaign, one audience, up to three competitors or alternatives, and a concise report on likely failure points, proof gaps, comparison pull, and ranked test ideas.

This is meant to sit before the next CRO sprint, as an outside buyer read on what the page makes clear, what it makes people doubt, and what should be tested first.

The sample report is here: https://momus.studio/sample-report.html

Would you want to try it on one page you're already auditing or optimizing?

Best,
Rebecca""",
    "Major Clicks": """Subject: Funnel stress-test idea for client landing pages

Hi Major Clicks team,

I saw that you run strategy, creative, and landing pages as one discipline, especially around post-click experience and ad-to-page message match.

I'm launching Momus Studio, a simulated audience pre-mortem studio for marketers and agencies. The beta offer is a $750 Synthetic Buyer Lab: one landing page or campaign, one audience, up to three competitors or alternatives, and a concise report on likely failure points, proof gaps, comparison pull, and ranked test ideas.

The research discipline behind it is here if useful: https://momus.studio/research.html

It seems like it could be useful before a client page goes into the next round of traffic or CRO work.

Do you have one client page you'd want stress-tested before the next round of spend?

Best,
Rebecca""",
    "AVT Social": """Subject: Synthetic buyer read for a full-funnel client page

Hi AVT Social team,

I saw that you work across paid ads, sales funnel design, offer positioning, landing pages, and conversion optimization for coaches, consultants, and creators.

I'm launching Momus Studio, a simulated audience pre-mortem studio for marketers and agencies. The first beta is a $750 Synthetic Buyer Lab: one landing page or campaign, one audience, up to three competitors or alternatives, and a concise report on likely failure points, proof gaps, comparison pull, and ranked test ideas.

It could be useful before a funnel refresh, webinar/VSL push, or campaign launch where the page needs to carry more of the conversion work.

The self-audit is here if useful: https://momus.studio/case-study.html

Would you want one client funnel stress-tested before the next round of traffic?

Best,
Rebecca""",
}


def read_rows() -> tuple[list[str], list[dict[str, str]]]:
    with TRACKER.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def write_rows(fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with TRACKER.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def find_row(rows: list[dict[str, str]], prospect: str) -> dict[str, str]:
    needle = prospect.casefold()
    matches = [
        row
        for row in rows
        if row.get("business_or_agency", "").casefold() == needle
        or row.get("contact_name", "").casefold() == needle
    ]
    if not matches:
        raise SystemExit(f"No tracker row found for: {prospect}")
    if len(matches) > 1:
        names = ", ".join(row.get("business_or_agency", "") or row.get("contact_name", "") for row in matches)
        raise SystemExit(f"Multiple rows matched {prospect}: {names}")
    return matches[0]


def command_list(args: argparse.Namespace) -> int:
    _, rows = read_rows()
    status = args.status
    rows = [row for row in rows if not status or row.get("status") == status]
    if not rows:
        print("No matching rows.")
        return 0
    for row in rows:
        name = row.get("business_or_agency") or row.get("contact_name") or "(unnamed)"
        route = row.get("email_or_profile") or row.get("website") or "(no route)"
        print(f"{row.get('status',''):<17} {name:<24} {route} | next: {row.get('next_step','')}")
    return 0


def command_summary(_: argparse.Namespace) -> int:
    _, rows = read_rows()
    counts = Counter(row.get("status", "") or "(blank)" for row in rows)
    for status, count in sorted(counts.items()):
        print(f"{status}: {count}")
    return 0


def row_name(row: dict[str, str]) -> str:
    return row.get("business_or_agency") or row.get("contact_name") or "(unnamed)"


def prospect_score(row: dict[str, str]) -> int:
    name = row_name(row)
    if row.get("segment") == "warm_network":
        return 11
    return PROSPECT_SCORES.get(name, 0)


def recommended_rows(rows: list[dict[str, str]], limit: int) -> list[dict[str, str]]:
    ready = [row for row in rows if row.get("status") == "ready_to_contact"]

    warm = [row for row in ready if row.get("segment") == "warm_network"]
    cold = [row for row in ready if row.get("segment") != "warm_network"]

    warm = sorted(warm, key=lambda row: (int(row.get("priority") or 99), row_name(row)))
    cold = sorted(
        cold,
        key=lambda row: (-prospect_score(row), int(row.get("priority") or 99), row_name(row)),
    )

    send_block = warm[:2] + cold
    return send_block[:limit]


def command_next(args: argparse.Namespace) -> int:
    _, rows = read_rows()
    picks = recommended_rows(rows, args.limit)
    if not picks:
        print("No ready_to_contact rows.")
        return 0

    print(f"Next {len(picks)} recommended sends:")
    for index, row in enumerate(picks, 1):
        name = row_name(row)
        route = row.get("email_or_profile") or row.get("website") or "(no route)"
        score = prospect_score(row)
        print(f"{index}. {name} | {row.get('segment')} | score {score} | {route}")
        print(f"   next: {row.get('next_step')}")
        if row.get("notes"):
            print(f"   notes: {row.get('notes')}")

    print("\nTracker commands after sending:")
    today = args.date
    follow_up = follow_up_date(args)
    for row in picks:
        name = row_name(row)
        if row.get("segment") == "warm_network":
            print(
                f'python3 commercial/outreach/track_outreach.py mark "{name}" '
                f'--status contacted --last-touch {today} --next-step "Follow up {follow_up}" '
                f'--contact-name "{{{{real_name}}}}" --route "{{{{text/email/DM}}}}" '
                f'--note "Sent warm referral ask."'
            )
            continue

        note = "Sent outreach."
        if name == "Clickalu":
            note = "Sent Message 2, proof link sample report."
        elif name == "Major Clicks":
            note = "Sent Message 1, proof link case study."
        elif name == "AVT Social":
            note = "Sent Message 4, proof link case study."
        print(
            f'python3 commercial/outreach/track_outreach.py mark "{name}" '
            f'--status contacted --last-touch {today} --next-step "Follow up {follow_up}" '
            f'--note "{note}"'
        )
    print(f'python3 commercial/outreach/track_outreach.py update-dashboard --date {today} --notes "First sends updated"')
    return 0


def draft_for_row(row: dict[str, str]) -> str:
    name = row_name(row)
    if row.get("segment") == "warm_network":
        return WARM_REFERRAL_DRAFT
    return COLD_DRAFTS.get(name, "Draft not embedded yet. Use the linked send sheet.")


def command_send_pack(args: argparse.Namespace) -> int:
    _, rows = read_rows()
    picks = recommended_rows(rows, args.limit)
    if not picks:
        print("No ready_to_contact rows.")
        return 0

    follow_up = follow_up_date(args)
    lines: list[str] = [
        f"# Momus Studio Send Pack — {args.date}",
        "",
        "Send manually. Do not mark rows contacted until the message has actually been sent.",
        "",
        "## Send Order",
        "",
        "| Slot | Prospect | Segment | Route | Score | Follow-Up |",
        "|---:|---|---|---|---:|---|",
    ]

    for index, row in enumerate(picks, 1):
        route = row.get("email_or_profile") or row.get("website") or "(no route)"
        lines.append(
            f"| {index} | {row_name(row)} | {row.get('segment')} | `{route}` | "
            f"{prospect_score(row)} | {follow_up} |"
        )

    lines.extend(["", "## Drafts", ""])
    for index, row in enumerate(picks, 1):
        lines.extend(
            [
                f"### {index}. {row_name(row)}",
                "",
                f"Route: `{row.get('email_or_profile') or row.get('website') or '(no route)'}`",
                "",
                "```text",
                draft_for_row(row),
                "```",
                "",
            ]
        )

    lines.extend(["## Tracker Commands After Sending", "", "```bash"])
    today = args.date
    for row in picks:
        name = row_name(row)
        if row.get("segment") == "warm_network":
            lines.append(
                f'python3 commercial/outreach/track_outreach.py mark "{name}" '
                f'--status contacted --last-touch {today} --next-step "Follow up {follow_up}" '
                f'--contact-name "{{{{real_name}}}}" --route "{{{{text/email/DM}}}}" '
                f'--note "Sent warm referral ask."'
            )
            continue
        note = "Sent outreach."
        if name == "Clickalu":
            note = "Sent Message 2, proof link sample report."
        elif name == "Major Clicks":
            note = "Sent Message 1, proof link case study."
        elif name == "AVT Social":
            note = "Sent Message 4, proof link case study."
        lines.append(
            f'python3 commercial/outreach/track_outreach.py mark "{name}" '
            f'--status contacted --last-touch {today} --next-step "Follow up {follow_up}" '
            f'--note "{note}"'
        )
    lines.append(f'python3 commercial/outreach/track_outreach.py update-dashboard --date {today} --notes "First sends updated"')
    lines.append("```")
    lines.append("")

    output = Path(args.output) if args.output else ROOT / f"send_pack_{args.date}.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(output)
    return 0


def dashboard_row(date: str, notes: str) -> str:
    _, rows = read_rows()
    touched_today = [row for row in rows if row.get("last_touch") == date]
    added = sum(1 for row in rows if row.get("status") in {"ready_to_contact", "researched", "contacted", "follow_up", "conversation", "proposal", "won"})
    messages = sum(1 for row in touched_today if row.get("status") in {"contacted", "follow_up", "conversation", "proposal", "won"})
    followups = sum(1 for row in touched_today if row.get("status") == "follow_up")
    replies = sum(1 for row in touched_today if row.get("status") in {"conversation", "proposal", "won"})
    conversations = sum(1 for row in rows if row.get("status") in {"conversation", "proposal", "won"})
    proposals = sum(1 for row in rows if row.get("status") in {"proposal", "won"})
    paid_clients = sum(1 for row in rows if row.get("status") == "won")
    return (
        f"| {date} | {added} | {messages} | {followups} | {replies} | "
        f"{conversations} | {proposals} | {paid_clients} | {notes} |"
    )


def command_dashboard(args: argparse.Namespace) -> int:
    print(dashboard_row(args.date, args.notes))
    return 0


def command_update_dashboard(args: argparse.Namespace) -> int:
    row = dashboard_row(args.date, args.notes)
    lines = DASHBOARD.read_text(encoding="utf-8").splitlines()
    marker = "|---|---:|---:|---:|---:|---:|---:|---:|---|"
    try:
        marker_index = lines.index(marker)
    except ValueError as exc:
        raise SystemExit(f"Could not find scoreboard table marker in {DASHBOARD}") from exc

    replaced = False
    insert_index = marker_index + 1
    for index in range(marker_index + 1, len(lines)):
        line = lines[index]
        if not line.startswith("|"):
            insert_index = index
            break
        parts = [part.strip() for part in line.strip("|").split("|")]
        if parts and parts[0] == args.date:
            lines[index] = row
            replaced = True
            break
    else:
        insert_index = len(lines)

    if not replaced:
        lines.insert(insert_index, row)

    action = "Replaced" if replaced else "Inserted"
    print(f"{action} dashboard row:")
    print(row)
    if args.dry_run:
        print("Dry run only; no file written.")
        return 0

    DASHBOARD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {DASHBOARD}")
    return 0


def command_mark(args: argparse.Namespace) -> int:
    fieldnames, rows = read_rows()
    row = find_row(rows, args.prospect)

    before = dict(row)
    row["status"] = args.status
    if args.last_touch:
        row["last_touch"] = args.last_touch
    if args.next_step:
        row["next_step"] = args.next_step
    if args.note:
        existing = row.get("notes", "")
        separator = " " if existing and not existing.endswith(" ") else ""
        row["notes"] = f"{existing}{separator}{args.note}".strip()
    if args.contact_name:
        row["contact_name"] = args.contact_name
    if args.route:
        row["email_or_profile"] = args.route

    name = row.get("business_or_agency") or row.get("contact_name") or args.prospect
    print(f"Updating: {name}")
    for key in ["status", "last_touch", "next_step", "notes", "contact_name", "email_or_profile"]:
        if before.get(key, "") != row.get(key, ""):
            print(f"- {key}: {before.get(key, '')!r} -> {row.get(key, '')!r}")

    if args.dry_run:
        print("Dry run only; no file written.")
        return 0

    write_rows(fieldnames, rows)
    print(f"Wrote {TRACKER}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track Momus Studio outreach.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List prospects, optionally filtered by status.")
    list_parser.add_argument("--status", default="ready_to_contact")
    list_parser.set_defaults(func=command_list)

    summary_parser = subparsers.add_parser("summary", help="Count prospects by status.")
    summary_parser.set_defaults(func=command_summary)

    next_parser = subparsers.add_parser("next", help="Show the next recommended outreach sends and tracker commands.")
    next_parser.add_argument("--limit", type=int, default=5)
    next_parser.add_argument("--date", default=dt.date.today().isoformat())
    next_parser.set_defaults(func=command_next)

    send_pack_parser = subparsers.add_parser("send-pack", help="Write a Markdown pack with recommended sends, drafts, and tracker commands.")
    send_pack_parser.add_argument("--limit", type=int, default=5)
    send_pack_parser.add_argument("--date", default=dt.date.today().isoformat())
    send_pack_parser.add_argument("--output", default="")
    send_pack_parser.set_defaults(func=command_send_pack)

    dashboard_parser = subparsers.add_parser("dashboard-row", help="Print a paste-ready outreach dashboard row.")
    dashboard_parser.add_argument("--date", default=dt.date.today().isoformat())
    dashboard_parser.add_argument("--notes", default="Tracker snapshot")
    dashboard_parser.set_defaults(func=command_dashboard)

    update_dashboard_parser = subparsers.add_parser("update-dashboard", help="Insert or replace today's outreach dashboard row.")
    update_dashboard_parser.add_argument("--date", default=dt.date.today().isoformat())
    update_dashboard_parser.add_argument("--notes", default="Tracker snapshot")
    update_dashboard_parser.add_argument("--dry-run", action="store_true")
    update_dashboard_parser.set_defaults(func=command_update_dashboard)

    mark_parser = subparsers.add_parser("mark", help="Update one prospect row.")
    mark_parser.add_argument("prospect", help="Business/contact name to update.")
    mark_parser.add_argument("--status", required=True)
    mark_parser.add_argument("--last-touch", default=dt.date.today().isoformat())
    mark_parser.add_argument("--next-step", default="")
    mark_parser.add_argument("--note", default="")
    mark_parser.add_argument("--contact-name", default="")
    mark_parser.add_argument("--route", default="")
    mark_parser.add_argument("--dry-run", action="store_true")
    mark_parser.set_defaults(func=command_mark)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
