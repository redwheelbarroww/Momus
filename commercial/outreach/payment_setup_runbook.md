# Payment Setup Runbook

Use this to create the first private payment path for the Synthetic Buyer Lab beta. Keep it simple: one fixed-price service, paid before work starts.

## Recommendation

Best first choice:

`Stripe Payment Link`

Good fallback if Stripe setup slows you down:

`Square invoice` or `PayPal invoice`

The goal is not a polished checkout flow. The goal is a clear, paid commitment for the first beta client.

## Product / Invoice Fields

Product or service name:

```text
Synthetic Buyer Lab Beta
```

Price:

```text
$750
```

Quantity:

```text
1
```

Description:

```text
One focused funnel, offer, campaign, product idea, or plan; one target audience; up to three competitors or alternatives; simulated audience pre-mortem report; and 3 to 5 business day turnaround after intake is complete.
```

Short checkout description:

```text
Fixed-scope simulated audience pre-mortem for one business decision.
```

Confirmation message:

```text
Thanks. I'll follow up with the intake confirmation and next steps.
```

## What To Collect

Required:

- customer name
- customer email
- billing details required by the payment provider

Optional:

- business name

Do not collect full intake inside the checkout. Use the private intake page after payment:

```text
https://momus.studio/intake.html
```

## Invoice / Checkout Memo

Use this in invoice notes, checkout description, or the email thread:

```text
Synthetic Buyer Lab Beta is a fixed-scope research service. It includes one focused funnel, landing page, offer, campaign, product idea, or plan; one target audience; up to three competitors or alternatives; and one written report. It does not include implementation, ad account review, analytics audit, customer interviews, or unlimited revisions. Findings are directional synthetic research, not real customer quotations or guaranteed performance outcomes.
```

## Payment Link Email

Subject:

```text
Momus Studio beta payment link
```

Body:

```text
Hi {{first_name}},

Here is the payment link for the Synthetic Buyer Lab beta:

{{payment_link}}

Scope:

- one focused funnel, offer, campaign, product idea, or plan
- one target audience
- up to three competitors or alternatives
- 25 to 50 simulated audience sessions
- concise report with likely failure points, coded friction, and ranked recommendations

Turnaround is 3 to 5 business days after payment and intake are complete.

Once payment is complete, use this intake page:

https://momus.studio/intake.html

Best,
Rebecca
```

## Refund / Scope Posture

Use this if needed:

```text
If I review the intake and the project is not a fit for the beta scope, I'll refund the payment or suggest a narrower scope before starting. Once the study run begins, the beta fee covers the research work already underway.
```

## After Payment Notification

Immediately:

1. Mark the prospect as `won` in `prospecting_sheet.csv`.
2. Increment paid clients in `outreach_dashboard.md`.
3. Send the kickoff reply from `first_client_close_pack.md`.
4. Ask them to complete `https://momus.studio/intake.html`.
5. Follow `../workflows/paid_client_delivery_runbook.md`.

Do not begin the run until:

- payment is received
- intake is complete enough to run
- scope matches the beta boundaries

## Bookkeeping Note

Save locally:

- payment provider used
- payment date
- payer email
- client/business name
- agreed funnel URL
- agreed delivery due date

Do not commit receipts, billing records, tax IDs, client financial data, or private client material to the public site repo.
