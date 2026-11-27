# Payment Readiness Checklist

Use this before the first prospect says yes. The goal is to avoid losing momentum between scope acceptance and payment.

## Minimum Ready State

- Provider chosen: Stripe Payment Link, Square invoice, or PayPal invoice
- Product name: `Synthetic Buyer Lab Beta`
- Price: `$750`
- Quantity: `1`
- Customer email collected
- Billing name collected
- Confirmation message set
- Intake URL ready: `https://momus.studio/intake.html`
- Scope memo ready: `first_client_close_pack.md`
- Payment email ready: `payment_setup_runbook.md`

## Product Description

```text
One focused funnel, offer, campaign, product idea, or plan; one target audience; up to three competitors or alternatives; simulated audience pre-mortem report; and 3 to 5 business day turnaround after intake is complete.
```

## Short Checkout Description

```text
Fixed-scope simulated audience pre-mortem for one business decision.
```

## Confirmation Message

```text
Thanks. I’ll follow up with the intake confirmation and next steps.
```

## Invoice / Checkout Memo

```text
Synthetic Buyer Lab Beta is a fixed-scope research service. It includes one focused funnel, landing page, offer, campaign, product idea, or plan; one target audience; up to three competitors or alternatives; and one written report. It does not include implementation, ad account review, analytics audit, customer interviews, or unlimited revisions. Findings are directional synthetic research, not real customer quotations or guaranteed performance outcomes.
```

## Do Not Add Yet

- recurring billing
- intake questions inside checkout
- public checkout link on the website
- discounts
- multi-tier pricing
- implementation add-ons

## After Payment

1. Mark the tracker row as `won`.
2. Update `outreach_dashboard.md`.
3. Send the kickoff reply from `first_client_close_pack.md`.
4. Ask for intake via `https://momus.studio/intake.html`.
5. Prepare the run folder with `../pipeline/prepare_paid_run.py`.
6. Follow `../workflows/paid_client_delivery_runbook.md`.

Tracker command:

```bash
python3 commercial/outreach/track_outreach.py mark "{{prospect}}" --status won --last-touch 2026-05-31 --next-step "Paid; collect intake and start run" --note "Payment received for $750 beta."
python3 commercial/outreach/track_outreach.py update-dashboard --date 2026-05-31 --notes "First paid beta received"
```
