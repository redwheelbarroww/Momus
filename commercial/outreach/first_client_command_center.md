# First Client Command Center

Use this as the launch cockpit for closing the first paid Momus Studio beta client.

## Current Status

| Area | Status | Evidence / link |
|---|---|---|
| Public site | Ready | `https://momus.studio/` |
| Paid traffic page | Ready | `https://momus.studio/paid-traffic.html` |
| Research proof | Ready | `https://momus.studio/research.html` |
| Case study proof | Ready | `https://momus.studio/case-study.html` |
| Sample report | Ready | `https://momus.studio/sample-report.html` |
| Application form | Ready | `https://momus.studio/apply.html` |
| Private client intake | Ready | `https://momus.studio/intake.html` |
| Core pitch | Ready | `../positioning/core_pitch.md` |
| Distribution drafts | Ready | `../../publishing/working_paper_001_distribution_command_center.md` |
| Launch console | Ready | `launch_console.html` |
| LinkedIn page | Manual action needed | Use `../linkedin/page_setup.md` |
| Payment link | Manual action needed | Use `payment_setup_runbook.md` |
| Payment readiness | Ready | Use `payment_readiness_checklist.md` |
| First outreach batch | Ready | Use `first_five_send_sheet_2026-05-28.md` |
| Cold-send priority | Ready | Use `first_send_priority_2026-05-31.md` |
| Reply path | Ready | Use `first_reply_console.html` |
| Close path | Ready | Use `first_client_close_pack.md` |
| Delivery path | Ready | Use `../workflows/paid_client_delivery_runbook.md` |

## Today’s Win Condition

Do these in order:

1. Open `launch_console.html`.
2. Create the Momus Studio LinkedIn Page if you have the focus for it.
3. Create a private `$750` payment link or invoice template.
4. Send 2 warm referral asks and 1 cold agency message.
5. Publish the research launch post from the Momus page if the page exists.
6. Update `outreach_dashboard.md`.

Stop after that. Do not keep polishing before sending.

If publishing Substack or X today, use:

`../../publishing/working_paper_001_distribution_command_center.md`

## LinkedIn Page Fields

Page type:

`Company/organization`

Page name:

`Momus Studio`

Public LinkedIn URL:

`momus-studio`

Website:

`https://momus.studio`

Industry:

`Market Research`

Fallback industry:

`Marketing Services`

Organization size:

`Self-employed` or `1 employee`

Organization type:

`Privately Held`

Tagline:

`Know where it will fail before the market tells you.`

Logo:

`/Users/rebeccaluxton/gastown-sandbox-momus/commercial/linkedin/logo.png`

Cover:

`/Users/rebeccaluxton/gastown-sandbox-momus/commercial/linkedin/cover_company.png`

Button:

`Visit website`

Button URL:

`https://momus.studio/paid-traffic.html?utm_source=linkedin&utm_medium=organic_social&utm_campaign=linkedin_page_launch&utm_content=page_button&utm_term=company_page`

About:

```text
Momus Studio runs simulated audience pre-mortems for marketers, agencies, founders, and operators with decisions they want to pressure-test before launch.

The first product, Synthetic Buyer Lab, stress-tests one funnel, offer, campaign, product idea, or business plan with controlled synthetic audience cohorts. The output is a concise report showing where the effort is likely to fail, what the audience understands, what they doubt, what alternatives they compare against, and which fixes, questions, or tests should be prioritized before more time or money goes live.

Momus Studio is currently accepting a small number of beta audits for paid traffic funnels, client landing pages, campaign launches, offer tests, and early business plans where one better lead, customer, partner, or strategic choice is worth more than the audit.
```

First post:

```text
Momus Studio is publishing its first independent working paper:

Do AI advice systems change their answers when identity signals change?

We audited 895 single-turn advice responses across three commercial LLMs, five high-stakes decision scenarios, and six controlled demographic-signal bundles.

The early result is intentionally narrow: some advice behaviors were measurably sensitive to explicit identity declarations, even when the underlying question stayed fixed.

This is the same evidence discipline behind Synthetic Buyer Lab: controlled cohorts, coded traces, careful caveats, and claims that stay inside the data.

https://momus.studio/research.html
```

Safety:

- Do not list Momus as a role on your personal profile yet.
- Do not invite current coworkers.
- Keep posts brand-led.

## Payment Link Fields

For full setup details, use `payment_setup_runbook.md`.

Provider:

`Stripe Payment Link`, `Square invoice`, or `PayPal invoice`

Product/service name:

`Synthetic Buyer Lab Beta`

Price:

`$750`

Quantity:

`1`

Description:

```text
One focused funnel, offer, campaign, product idea, or plan; one audience; up to three competitors or alternatives; simulated audience pre-mortem report; 3 to 5 business day turnaround after intake.
```

Collect:

- customer email
- billing name

Do not use recurring billing.

Confirmation message:

```text
Thanks. I’ll follow up with the intake confirmation and next steps.
```

Keep this payment link private. Send it only after the prospect confirms fit.

## First Three Sends

Send only 2 to 3 first. Recommended first-client order:

1. Personal contact 1
2. Personal contact 2
3. Clickalu

Use `first_send_console_2026-05-31.html` or `send_pack_2026-05-31.md`.

Fastest path: open `first_send_console_2026-05-31.html`, personalize the two warm asks, and use the prefilled Clickalu email button.

If you want to send more cold agency emails after that, use `first_three_mailto_launcher.html`.

Tracker rows are already queued in `prospecting_sheet.csv` as `ready_to_contact`.

Tracking after each send:

- status: `contacted`
- last touch: `2026-05-31`
- next step: `Follow up 2026-06-02`
- notes: route used, message variant, and proof link

If there is no reply by 2026-06-02, open `first_three_followup_launcher.html` and send the matching follow-up drafts.

Tracker helper:

```bash
python3 commercial/outreach/track_outreach.py list
python3 commercial/outreach/track_outreach.py summary
python3 commercial/outreach/track_outreach.py next --date 2026-05-31
python3 commercial/outreach/track_outreach.py send-pack --date 2026-05-31 --limit 3
python3 commercial/outreach/track_outreach.py mark Clickalu --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 2, proof link sample report."
python3 commercial/outreach/track_outreach.py mark "Major Clicks" --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 1, proof link case study."
python3 commercial/outreach/track_outreach.py mark "AVT Social" --status contacted --last-touch 2026-05-31 --next-step "Follow up 2026-06-02" --note "Sent Message 4, proof link case study."
python3 commercial/outreach/track_outreach.py dashboard-row --date 2026-05-31 --notes "First sends updated"
python3 commercial/outreach/track_outreach.py update-dashboard --date 2026-05-31 --notes "First sends updated" --dry-run
```

## Warm Referral Asks

Warm intros may close faster than cold agency emails.

Fastest path: open `warm_referral_launcher.html`, pick the draft that matches the person, personalize `{{first_name}}`, and send by text, email, or DM.

Tracker rows are queued in `prospecting_sheet.csv` as `Personal contact 1` through `Personal contact 5`. Replace those placeholders with real names as you send.

## If A Reply Comes In

If they ask for more info:

- Open `first_reply_console.html`.
- Use `reply_bank.md`.
- Ask for one specific funnel, offer, campaign, product idea, or plan.

If they have a specific asset or decision:

- Use the 15-minute fit call in `first_client_close_pack.md`.

If they are ready:

- Send scope confirmation.
- Send private payment link.
- After payment, send `https://momus.studio/intake.html`.

If they ask whether this is just AI:

- Explain cohort/traces/coding workflow.
- Send `https://momus.studio/research.html` for the evidence discipline.
- Send `https://momus.studio/case-study.html`.

## After Payment

Use:

- `https://momus.studio/intake.html`
- `../workflows/paid_client_delivery_runbook.md`

Run shape for a live page:

```bash
python3 commercial/pipeline/run_llm_study.py \
  --client "{{client_name}}" \
  --url "{{funnel_url}}" \
  --offer "{{offer}}" \
  --target-buyer "{{target_buyer}}" \
  --conversion-goal "{{conversion_goal}}" \
  --competitor "{{competitor_1_url}}" \
  --competitor "{{competitor_2_url}}" \
  --competitor "{{competitor_3_url}}" \
  --sessions-per-cohort 5 \
  --client-slug "{{client_slug}}"
```

Run shape for an offer, campaign, product idea, or plan without a live page:

```bash
python3 commercial/pipeline/run_llm_study.py \
  --client "{{client_name}}" \
  --context-file "commercial/runs/{{client_slug}}/{{date}}/assets.md" \
  --offer "{{offer_or_plan}}" \
  --target-buyer "{{target_audience}}" \
  --conversion-goal "{{desired_action_or_decision}}" \
  --competitor "{{alternative_1}}" \
  --competitor "{{alternative_2}}" \
  --competitor "{{alternative_3}}" \
  --sessions-per-cohort 5 \
  --client-slug "{{client_slug}}"
```

QA before sending report:

- trace count matches scope
- `coded_findings.csv` populated
- report does not present synthetic traces as real customer quotes
- recommendations tie back to evidence
- no guaranteed performance claims
