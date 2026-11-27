# Paid Client Delivery Runbook

Use this after a client has paid for a Synthetic Buyer Lab beta and submitted intake.

## Delivery Goal

Deliver a useful, defensible beta report in 3 to 5 business days:

- one focused funnel, landing page, offer, campaign, product idea, or plan
- one target audience
- up to three competitors or alternatives
- 25 to 50 simulated audience sessions when scope allows
- coded friction/opportunity findings
- ranked recommendations tied to saved traces

## Before Starting

Confirm all are true:

- Payment received.
- Scope is fixed in the email thread or proposal.
- Intake is complete enough to run.
- Client understands outputs are synthetic buyer traces, not real customer quotes.
- No confidential client material is being added to a public repo or deployed site.

## Create The Run Folder

From the Momus repo:

Fast path after paid scope and intake are clear:

```bash
python3 commercial/pipeline/prepare_paid_run.py \
  --client "{{client_name}}" \
  --client-slug "{{client_slug}}" \
  --contact-name "{{contact_name}}" \
  --contact-email "{{contact_email}}" \
  --asset-or-decision "{{asset_or_decision}}" \
  --url "{{funnel_url}}" \
  --offer "{{offer_or_plan}}" \
  --target-buyer "{{target_audience}}" \
  --conversion-goal "{{desired_action_or_decision}}" \
  --traffic-source "{{traffic_source_or_launch_context}}" \
  --competitor "{{competitor_1_name_or_url}}" \
  --competitor "{{competitor_2_name_or_url}}" \
  --competitor "{{competitor_3_name_or_url}}"
```

This writes `intake.yaml`, `assets.md`, `README.md`, and `RUN_COMMAND.md`.

Manual folder-only path:

```bash
python3 commercial/pipeline/new_run.py {{client_slug}}
```

Example:

```bash
python3 commercial/pipeline/new_run.py acme-paid-landing
```

This creates:

```text
commercial/runs/{{client_slug}}/{{date}}/
```

Then fill:

- `intake.yaml`
- `assets.md`

## Map Intake To Runner Fields

Use the intake email or `intake.yaml`:

| Intake field | Runner argument |
|---|---|
| Business or agency | `--client` |
| Funnel or landing page URL, if live | `--url` |
| Offer, campaign, product idea, or plan | `--offer` |
| Target audience | `--target-buyer` |
| Desired action or decision | `--conversion-goal` |
| Context brief, if no live URL | `--context-file` |
| Competitor/alternative URLs | repeat `--competitor` |

## Run The Study

Starter beta command:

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

Use fewer sessions only if the beta scope or timeline requires it. The public offer says 25 to 50 simulated audience sessions; 5 cohorts times 5 sessions produces 25 traces.

Context-only beta command for an offer, campaign, product idea, or plan without a live URL:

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

Use `--url` and `--context-file` together when there is a live page plus extra campaign, audience, sales-note, or client-context material.

If re-running because of a setup mistake, use a fresh dated run folder where possible. Use `--overwrite` only for local testing before client delivery.

## Expected Outputs

The runner should produce:

- `captures/context.txt`
- `captures/page.txt` when a URL is provided
- `assets.md`
- `run_config.json`
- `traces/*.raw.json`
- `traces/*.md`
- `coded_findings.csv`
- `report.md`
- `summary.md`

## QA Checklist

Before sending the report:

- Open `run_config.json` and confirm the client, URL or context file, offer, target audience, desired action, and competitors/alternatives are correct.
- Confirm trace count matches promised scope.
- Confirm `coded_findings.csv` is populated.
- Read `report.md` end to end.
- Remove or rewrite any claim that sounds like a real customer quote.
- Ensure every recommendation is tied to trace evidence or clearly marked as interpretation.
- Add a short executive summary if the generated one is too thin.
- Add a method note if the client may forward the report internally.
- Make sure the report does not promise conversion lift or guaranteed performance.

## Delivery Email

Subject: Synthetic Buyer Lab report

Hi {{first_name}},

The Synthetic Buyer Lab report is ready.

The strongest pattern was:

`{{one_sentence_summary}}`

I’d start with the top ranked action, then use the test backlog to decide what is worth changing before the next round of traffic or client review.

Important note: the traces are synthetic buyer scenarios, not real customer quotes. They are best used as directional research alongside analytics, customer conversations, sales notes, and experiment results.

Report attached:

`{{report_file_or_link}}`

Best,
Rebecca

## Optional Debrief Call

If a meeting is included, keep it to 30 minutes:

1. The main pattern.
2. The top three ranked actions.
3. The competitor or comparison insight.
4. What to test next.
5. What requires real customer/analytics evidence.

## After Delivery

Update:

- `commercial/outreach/outreach_dashboard.md`
- the relevant prospect row
- any private notes about objections, pricing, and what the client valued

Ask for one of:

- testimonial permission
- anonymized case study permission
- referral to another agency/operator
- permission to follow up after implementation
