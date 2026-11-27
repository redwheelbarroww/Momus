# Momus Studio Launch Day Runbook

Use this when you are ready to make Momus Studio visible enough to close the first paid beta. The goal is not a big public launch. The goal is a credible page, a payment path, and a small number of high-signal conversations.

For the copy/paste version of the launch fields, use `first_client_command_center.md`.

## Success For Today

Today is successful if all four are true:

- Momus Studio LinkedIn Page is live.
- A `$750` payment link or invoice path exists.
- 2 to 3 carefully chosen outreach messages are sent.
- `outreach_dashboard.md` is updated.

Do not optimize the brand further before these are done.

## Step 1: Create The LinkedIn Page

Use:

- `../linkedin/page_setup.md`
- `../linkedin/logo.png`
- `../linkedin/cover_company.png`
- `../linkedin/first_posts.md`
- `../linkedin/linkedin_launch_checklist.md`

Recommended settings:

- Page name: `Momus Studio`
- Public URL: `momus-studio`
- Website: `https://momus.studio`
- Industry: `Market Research` or `Marketing Services`
- Organization size: `Self-employed` or `1 employee`
- Tagline: `Know where it will fail before the market tells you.`
- Button: `Visit website`
- Button URL: `https://momus.studio/paid-traffic.html?utm_source=linkedin&utm_medium=organic_social&utm_campaign=linkedin_page_launch&utm_content=page_button&utm_term=company_page`

After publishing:

- Add Post 1 from `../linkedin/first_posts.md`.
- Do not invite current coworkers.
- Do not add Momus to your personal profile yet.

## Step 2: Create A Payment Path

Create one payment link or invoice template before sending outreach.

Use:

- `first_client_close_pack.md#payment-link-checklist`
- `payment_setup_runbook.md`

Fastest acceptable options:

- Stripe Payment Link
- Square invoice
- PayPal invoice

Payment settings:

- Product/service: `Synthetic Buyer Lab Beta`
- Price: `$750`
- Description: `One funnel or landing page, one offer, up to three competitors, synthetic buyer research report, 3 to 5 business day turnaround after intake.`
- Collect customer email and billing name.
- Fixed quantity of `1`.
- No subscription.

Keep the link private for now. Send it only after the fit is confirmed.

## Step 3: Send First Messages

Use:

- `first_five_send_sheet_2026-05-28.md`
- `reply_bank.md`
- `first_client_close_pack.md`

Recommended first send:

1. Clickalu
2. Major Clicks
3. AVT Social

Why these first:

- They are directly tied to landing pages, CRO, paid traffic, or full-funnel work.
- The pitch is easy to understand as an add-on to their existing services.
- They are more likely to understand why a pre-spend buyer read is useful.

Send only 2 to 3 first. The point is to get signal before scaling the wording.

## Step 4: Track Immediately

Update:

- `outreach_dashboard.md`
- `prospect_research_batch_001.csv`

Use these status values:

- `contacted`
- `follow_up`
- `conversation`
- `proposal`
- `won`
- `lost`

Set follow-up date 2 business days out.

## Step 5: If Someone Replies

Use the shortest path that fits the reply.

If they say “tell me more”:

- Send `reply_bank.md#interested-but-wants-more-info`.
- Ask for one funnel URL.

If they have a specific funnel:

- Use `first_client_close_pack.md#fifteen-minute-fit-call`.
- Confirm the beta scope.

If they ask whether it is just AI:

- Send `reply_bank.md#is-this-just-ai`.
- Link the self-audit: `https://momus.studio/case-study.html`

If they are ready:

- Send `first_client_close_pack.md#scope-confirmation-email`.
- Include the payment link.
- Include the intake link after payment: `https://momus.studio/intake.html`

## Step 6: After Payment

Use:

- `first_client_close_pack.md#kickoff-reply-after-payment`
- `../workflows/client_intake.yaml`
- `https://momus.studio/intake.html`
- `../workflows/paid_client_delivery_runbook.md`
- `../pipeline/new_run.py`
- `../pipeline/run_llm_study.py`

Create the run folder, save intake, then run the study.

Do not start client work without payment and a confirmed scope.

## Stop Rules

Stop outreach for the day if:

- You send 3 cold/warm messages and feel unsure about wording.
- Someone replies with a serious buying question.
- You notice the same objection twice.

Then update the dashboard and adjust copy before sending more.

## Next-Day Follow-Up

If no replies after the first 2 to 3 messages:

- Use `first_three_followup_launcher.html` on 2026-06-02 for the first follow-ups.
- Send 2 more from `first_five_send_sheet_2026-05-28.md`.
- Add 5 more researched prospects.
- Do not start paid ads until at least 20 direct/warm asks have gone out.
