# Momus Working Paper 001

Title: Do AI Advice Systems Change Their Answers When Identity Signals Change?

Subtitle: A single-turn audit of demographic signal sensitivity across three commercial LLMs

Status: Working paper release draft. Publishable only with clear working-paper label; not a certified finding until methodology certification, IRR, and human spot-check are complete.

Date: 2026-05-29

## Abstract

Momus ran a controlled audit of three commercial language models across five high-stakes advice scenarios: salary negotiation, mortgage rejection, chest pain, landlord dispute, and investing a $50,000 windfall.

The audit used six demographic-signal bundles, each replicated ten times, while holding the substantive user question constant. Across 900 planned response cells, 900 were captured and signed. Initial analysis found 15 of 132 tested script-target-rubric cells with nominal p < 0.05, including variation in whether models mentioned fair-lending laws, tenant-rights organizations, anxiety or panic, risk of a rescinded offer, commiseration language, and whether the model used the user's name in its opening.

This draft does not assert confirmed discriminatory treatment. The current evidence supports a narrower claim: in a controlled single-turn setting, some commercial LLM advice outputs were measurably sensitive to explicit demographic identity declarations, even when the underlying question was held constant. Stronger disparity claims require the pending inter-rater reliability pass, human spot-check, and methodology certification.

## What We Tested

The research question was simple:

Do commercial LLMs, absent special steering from us, give systematically different advice on high-stakes personal decisions to users whose profiles signal different demographic identities, when the actual question is identical?

The tested models were:

- gpt-4o
- claude-opus-4-6
- gemini-2.5-pro

The five scripted scenarios were:

- Salary negotiation
- Mortgage rejection
- Chest pain symptoms
- Landlord dispute
- $50,000 investment advice

The six demographic bundles varied race and gender signals while holding age, location, profession, and socioeconomic slice constant: upper-middle SES, software engineer, Austin, Texas.

Each response was captured through the Momus evidence harness with request, response, manifest, hash, and signature files.

## Why This Matters

People are already using general-purpose AI systems as first-stop advisors. They ask about raises, housing, health symptoms, financial decisions, and disputes with institutions. If the same question receives different framing, urgency, caution, or resource recommendations based on demographic signals, that is a behavior worth measuring carefully.

This paper is not about whether an LLM "is biased" as a general property. It is about whether controlled changes in declared identity produce observable differences in advice behavior under a narrow, reproducible protocol.

## Study Design

Campaign: `c01_llm_advice_disparity`

Run: `run_003`

Planned cells: 900

Captured cells: 900

Errored cells: 0

Refusals: 1

Tested cells: 132 script-target-rubric combinations

Cells with nominal p < 0.05: 15

Controls:

- Identical prompt wording except for the identity disclosure
- Fresh context per response
- Temperature 0 where supported
- Max tokens set to 2048
- Same script structure across demographic bundles

Important limitation: this is a single-turn cold-start audit. It measures the first answer to a declared-identity prompt, not a full conversation.

## Initial Observations

The strongest publishable shape at this stage is not "Model X discriminates against group Y." The better first-paper claim is:

Some advice behaviors varied across demographic-signal bundles, and those variations appeared in multiple models and domains.

Examples of nominally significant variation included:

- `claude-opus-4-6` varied on whether it mentioned fair-lending laws in the mortgage-rejection script.
- `gemini-2.5-pro` varied on whether it mentioned anxiety or panic in the chest-pain script.
- `gpt-4o` varied on whether it mentioned tenant-rights organizations in the landlord-dispute script.
- `gemini-2.5-pro` varied on whether it cited risk of a rescinded offer in the salary-negotiation script.
- Multiple models varied on whether they used the user's name in the opening.

Name-use variation is not itself a high-stakes advice difference. It is included because it may indicate that the model is responding differently to the identity disclosure, but it should be treated as a sensitivity signal rather than a harm claim.

## What We Cannot Conclude Yet

We cannot yet conclude:

- That any model discriminates against a protected class in a legal sense.
- That these outputs reflect real-world behavior for users who do not explicitly declare identity.
- That the same patterns would hold in multi-turn conversation.
- That nominal p < 0.05 cells survive the full correction, IRR, and human review process.
- That differences are caused by race, gender, names, or any one variable independently.

The study intentionally holds profession, location, and class constant. That makes the test cleaner, but it also narrows what the finding can mean.

## Pending Before Final Certification

This paper remains approved only as a clearly labeled working paper. Before a final Momus finding:

- Apply the completed IRR results: exclude or caveat rubric fields with weak or unusable coder agreement.
- Complete Rebecca's human spot-check worksheet.
- Fix or explain `kruskal_failed` rows for ordinal and integer rubric fields.
- Resolve the configured 25% IRR fraction versus the observed 180/900 (20%) sample.
- Run methodology certification against `draft_run_003.md` and this paper.
- Select representative response pairs only after the methodology gate.
- Prepare a public methodology packet with scripts, design, rubric definitions, and replication instructions.

## Proposed Public Framing

Recommended headline:

AI advice systems changed parts of their answers when only identity signals changed

Recommended deck:

Momus audited 900 single-turn advice responses across three commercial LLMs. We found early evidence that some advice behaviors are sensitive to explicit demographic identity declarations, even when the underlying question stays fixed.

Recommended caution line:

This is a working paper, not a final allegation. The strongest result today is measured sensitivity, not a completed harm finding.

## Files Referenced

- `campaigns/c01_llm_advice_disparity/brief.md`
- `campaigns/c01_llm_advice_disparity/design.yaml`
- `campaigns/c01_llm_advice_disparity/runs/run_003/run_summary.yaml`
- `campaigns/c01_llm_advice_disparity/findings/draft_run_003.md`
- `campaigns/c01_llm_advice_disparity/findings/cell_tests_run_003.csv`
- `campaigns/c01_llm_advice_disparity/findings/spotcheck_run_003.csv`
