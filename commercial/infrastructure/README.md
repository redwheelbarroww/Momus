# Momus Studio Infrastructure

This is the operating layer for the commercial studio. The goal is to make every client engagement repeatable: acquire lead, qualify, intake, run simulations, deliver report, capture testimonial or case-study material, and feed learning back into the offer.

## System Map

1. **Acquisition:** landing page, Meta ads, warm network, agency partnerships
2. **Qualification:** short form or booked call
3. **Intake:** client funnel, offer, buyer, competitors, analytics notes
4. **Run setup:** create run folder from `commercial/runs/_template`
5. **Simulation:** run cohort agents and save raw traces
6. **Coding:** tag friction, trust gaps, opportunities, and competitor pull
7. **Report:** deliver concise client report and ranked action list
8. **Follow-up:** testimonial, referral, retainer offer, anonymized case study

## Near-Term Build Priorities

- Replace `mailto:` CTA with a real form or scheduler
- Add privacy-safe analytics
- Create Meta pixel only after privacy copy and consent posture are decided
- Build a tiny run scaffolder so every project has the same folders
- Produce the first real sample report from a live public funnel

## Default Stack

- Static landing page to start
- Simple intake form first, CRM later
- CSV prospecting and pipeline before heavier tooling
- Markdown reports until PDF export is needed
- Local run folders for evidence discipline

## Non-Negotiables

- Do not present synthetic traces as real customers
- Do not promise conversion lift
- Do not use sensitive personal attributes in targeting or synthetic profiles for client ads
- Keep client materials out of public examples unless permission is explicit
- Store every run with enough context to reproduce the analysis
