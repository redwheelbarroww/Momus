# First Client Close Pack

Use this when a prospect replies with interest. The goal is to turn curiosity into a paid, tightly scoped beta without making the buyer do extra work.

## Close Criteria

Move to proposal only when all are true:

- They have a live funnel, landing page, campaign path, product idea, offer, or focused plan.
- The offer has meaningful economics: one better lead, call, sale, or retained client can plausibly be worth more than `$750`.
- They can name the target buyer and conversion goal.
- They have at least one competitor or alternative the buyer would consider.
- They understand this is a simulated audience pre-mortem, not real customer interviews or an analytics audit.

If any are missing, ask one clarifying question before proposing.

## Fifteen-Minute Fit Call

Opening:

`The goal here is just to see whether the beta would produce a useful decision for you. If it is not a fit, I’ll say that quickly.`

Questions:

1. What page, funnel, offer, campaign, product idea, or plan are you considering?
2. What action or decision should the audience take?
3. Where is the traffic coming from?
4. Who is the buyer, and what do they already believe before landing there?
5. What do you suspect is stopping conversion?
6. Which competitors or alternatives are most relevant?
7. What decision would you make differently if the report were useful?

Fit close:

`This sounds like a fit for the beta. I’d keep the scope to one focused decision: one page, funnel, offer, campaign, product idea, or plan; one target audience; and up to three competitors or alternatives. The output would be a concise report showing where it is likely to fail, what people doubt, what alternatives pull attention away, and what to change or test first. Beta price is $750, due before the run starts. Want me to send the scope and payment link?`

Not-fit close:

`I would not run this yet. The best moment is when there is a specific asset, audience, set of alternatives, and decision to make. I’d rather have this be useful than sell you a vague audit.`

## Scope Confirmation Email

Fast path:

```bash
python3 commercial/outreach/generate_beta_proposal.py \
  --prospect "{{prospect}}" \
  --first-name "{{first_name}}" \
  --asset-or-decision "{{asset_or_decision}}" \
  --url "{{funnel_url}}" \
  --offer-or-plan "{{offer_or_plan}}" \
  --target-audience "{{target_audience}}" \
  --conversion-goal "{{conversion_goal}}" \
  --traffic-source "{{traffic_source}}" \
  --competitors "{{competitors_or_alternatives}}" \
  --payment-link "{{payment_link}}"
```

Subject: Momus Studio beta scope

Hi {{first_name}},

This looks like a good fit for the Synthetic Buyer Lab beta.

Scope:

- Asset or decision: {{asset_or_decision}}
- Funnel/page if applicable: {{funnel_url}}
- Offer or plan: {{offer_or_plan}}
- Target audience: {{target_audience}}
- Desired action or decision: {{conversion_goal}}
- Traffic source or launch context: {{traffic_source}}
- Competitors/alternatives: {{competitors_or_alternatives}}

Deliverable:

- 25 to 50 simulated audience sessions
- likely failure points
- audience hesitation and trust-gap analysis
- competitor or alternative pull notes
- coded friction/opportunity findings
- ranked copy and test recommendations
- concise report with selected synthetic trace appendix

Beta price: `$750`

Turnaround: 3 to 5 business days after payment and intake are complete.

Important note: this is structured synthetic scenario research. It is designed to surface likely objections, failure points, and test priorities before more spend, launch work, pitch work, or redesign work. It should be used alongside real analytics, customer conversations, and sales data where available.

If this looks right, here is the payment link:

`{{payment_link}}`

Once payment is complete, send anything useful for context: current ad copy, analytics notes, known objections, sales-call notes, or pages you already consider competitors.

Client intake link:

`https://momus.studio/intake.html`

Best,
Rebecca

## Payment Link Checklist

Create one simple payment link before sending the scope confirmation.

Recommended settings:

- Product name: `Synthetic Buyer Lab Beta`
- Price: `$750`
- Quantity: fixed at `1`
- Description: `One focused funnel, offer, campaign, product idea, or plan; one audience; up to three competitors or alternatives; simulated audience pre-mortem report, 3 to 5 business day turnaround after intake.`
- Collect customer email.
- Collect billing name.
- Do not add recurring billing.
- Confirmation message: `Thanks. I’ll follow up with the intake confirmation and next steps.`

Suggested providers:

- Stripe Payment Link if Stripe is available.
- Square invoice or PayPal invoice if Stripe setup would slow the first sale.

The first close should optimize for clean payment and clear scope, not a complex checkout stack.

## Lightweight Terms To Include

Use this in the email thread or invoice notes:

`Synthetic Buyer Lab Beta is a fixed-scope research service. It includes one focused funnel, landing page, offer, campaign, product idea, or plan; one target audience; up to three competitors or alternatives; and one written report. It does not include implementation, ad account review, analytics audit, customer interviews, or unlimited revisions. Findings are directional synthetic research, not real customer quotations or guaranteed performance outcomes.`

## Kickoff Reply After Payment

Subject: Momus Studio beta kickoff

Hi {{first_name}},

Payment received. I’m starting the intake now.

Please send or confirm:

1. Funnel/page URL if applicable
2. Offer, campaign, product idea, or plan
3. Target audience
4. Desired action or decision
5. Traffic source or launch context
6. Top competitors or alternatives
7. Known objections, sales notes, or concerns
8. Anything you already suspect might fail

You can also use the intake page if that is easier:

`https://momus.studio/intake.html`

I’ll confirm the final scope before running the study and will send the report within 3 to 5 business days after intake is complete.

Best,
Rebecca

## Proposal Follow-Up

Send 2 business days after a scoped proposal if they have not paid:

Hi {{first_name}},

Quick follow-up on the Synthetic Buyer Lab beta. If the timing is right, the next step is payment and intake, then I can turn the report around in 3 to 5 business days.

If this is not the right page or campaign yet, no worries. The best use case is a funnel, offer, campaign, product idea, or plan where you are about to spend, rebuild, launch, or present a recommendation and want a sharper read on likely failure points first.

## After Close

Update:

- `outreach_dashboard.md`: increment proposals or paid clients.
- `prospect_research_batch_001.csv`: status, next step, notes.
- Create a run folder with `commercial/pipeline/prepare_paid_run.py`.
- Copy the intake into the run folder before generating traces.
- Follow `commercial/workflows/paid_client_delivery_runbook.md` for run, QA, and delivery.

Fast path:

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
