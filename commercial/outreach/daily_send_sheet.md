# Daily Send Sheet

Use this when sitting down to send messages.

## Before Sending

Open:

- `first_send_console_2026-05-31.html`
- `send_pack_2026-05-31.md`
- `first_three_mailto_launcher.html`
- `first_three_followup_launcher.html`
- `warm_referral_launcher.html`
- `first_send_priority_2026-05-31.md`
- `first_five_send_sheet_2026-05-28.md`
- `first_30_batch.csv`
- `linkedin_dm_sequences.md`
- `reply_bank.md`
- `beta_proposal_template.md`
- `first_client_close_pack.md`
- `payment_readiness_checklist.md`

Pick 5 rows only. Do not browse endlessly.

Start with the rows marked `ready_to_contact` in `prospecting_sheet.csv`.

## Five-Message Block

| Slot | Prospect | Segment | Angle | Link | Sent? | Follow-Up Date | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Personal contact 1 | Warm network | Ask for one intro, not a sale | `warm_referral_launcher.html` |  | 2026-06-02 | Replace placeholder with real name after sending |
| 2 | Personal contact 2 | Warm network | Ask for one intro, not a sale | `warm_referral_launcher.html` |  | 2026-06-02 | Replace placeholder with real name after sending |
| 3 | Clickalu | CRO landing page shop | Outside audience read before next CRO test | `first_three_mailto_launcher.html` |  | 2026-06-02 | Score 10; use Message 2; proof link sample report |
| 4 | Major Clicks | Paid media agency | Pre-mortem for client landing pages | `first_three_mailto_launcher.html` |  | 2026-06-02 | Score 10; use only if you want a second cold send |
| 5 | AVT Social | Full-funnel agency | Campaign/page pre-mortem | `first_three_mailto_launcher.html` |  | 2026-06-02 | Score 9; use only if momentum is good |

## Warm Referral Ask

Hey {{first_name}}, I’m launching Momus Studio: simulated audience pre-mortems for marketers and operators.

The useful phrase is: “know where it will fail before the market tells you.”

I’m looking for one or two beta clients at $750. Best fit is an agency, media buyer, founder, or business owner with one funnel, offer, campaign, product idea, or plan they want to pressure-test before spending more time or money.

Can you think of one person I should talk to?

## Agency/Freelancer Ask

Quick context: I’m launching Momus Studio, a simulated audience pre-mortem studio for marketers.

The first beta is a $750 Synthetic Buyer Lab: one landing page, offer, campaign, product idea, or focused plan; one audience; up to three competitors or alternatives; and a concise report on likely failure points, proof gaps, comparison pull, and test priorities.

Do you have one client page, offer, or campaign you’d want pressure-tested before the next round of traffic or testing?

## Follow-Up Timing

- Follow up 2 to 3 business days later.
- If no reply after one follow-up, move on.
- If they engage, ask for one specific funnel URL.

## After Sending

Update:

- status
- last_touch
- next_step
- notes

Then update `outreach_dashboard.md` scoreboard.

## Tracker Helper

List ready prospects:

```bash
python3 commercial/outreach/track_outreach.py list
```

Show the recommended send block and paste-ready tracker commands:

```bash
python3 commercial/outreach/track_outreach.py next --date 2026-05-31
```

Generate a single send pack with drafts and tracker commands:

```bash
python3 commercial/outreach/track_outreach.py send-pack --date 2026-05-31 --limit 3
```

Preview a tracker update:

```bash
python3 commercial/outreach/track_outreach.py mark "Personal contact 1" --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --contact-name "{{real_name}}" --route "{{text/email/DM}}" --note "Sent warm referral ask." --dry-run
python3 commercial/outreach/track_outreach.py mark Clickalu --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 2, proof link sample report." --dry-run
```

Apply the update by removing `--dry-run`.

Generate a paste-ready dashboard row:

```bash
python3 commercial/outreach/track_outreach.py dashboard-row --date 2026-05-31 --notes "First sends updated"
```

Or update the dashboard file directly:

```bash
python3 commercial/outreach/track_outreach.py update-dashboard --date 2026-05-31 --notes "First sends updated" --dry-run
```

Apply the dashboard update by removing `--dry-run`.
