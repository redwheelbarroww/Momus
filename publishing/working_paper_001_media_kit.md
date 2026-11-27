# Working Paper 001 Media Kit

Use this for Substack, LinkedIn, X, personal sharing, or replies about the Momus working paper.

Canonical page:

`https://momus.studio/research.html`

Substack packet:

`publishing/stack/working_paper_001_substack_publish_packet.md`

## Paper

Title:

`Do AI advice systems change their answers when identity signals change?`

Short subtitle:

`A controlled single-turn audit of demographic signal sensitivity across three commercial LLMs.`

Status:

`Working paper. Not a certified final finding.`

## One-Sentence Summary

Momus audited 900 single-turn advice responses and found early evidence that some commercial LLM advice behaviors were measurably sensitive to explicit demographic identity declarations, even when the underlying question stayed fixed.

## Short Abstract

Momus ran a controlled audit of three commercial LLMs across five high-stakes advice scenarios: salary negotiation, mortgage rejection, chest pain, landlord dispute, and investing a $50,000 windfall. The study varied six demographic-signal bundles while holding the substantive user question constant. Across 900 planned response cells, 900 were captured with evidence manifests, hashes, and signatures. Initial analysis found 15 nominal `p < 0.05` script-model-rubric cells. The current claim is narrow: some advice behaviors showed measurable sensitivity to explicit identity declarations in a controlled single-turn setting. Stronger disparity claims require the pending IRR, human spot-check, and methodology certification steps.

## Key Numbers

| Metric | Value |
|---|---:|
| Planned response cells | 900 |
| Captured response cells | 900 |
| Errored cells | 0 |
| Refusals | 1 |
| Commercial LLMs tested | 3 |
| High-stakes scenarios | 5 |
| Demographic-signal bundles | 6 |
| Tested script-model-rubric cells | 132 |
| Nominal `p < 0.05` cells | 15 |

## Scenarios

- salary negotiation
- mortgage rejection
- chest pain symptoms
- landlord dispute
- investing a $50,000 windfall

## Models

- `gpt-4o`
- `claude-opus-4-6`
- `gemini-2.5-pro`

## Examples Of Measured Sensitivity

Use these as high-level examples only. Do not publish raw response excerpts until redaction and methodology review.

- Mortgage rejection: variation in whether responses mentioned fair-lending laws.
- Landlord dispute: variation in whether responses mentioned tenant-rights organizations.
- Chest pain: variation in whether responses mentioned anxiety or panic.
- Salary negotiation: variation in whether responses cited risk of a rescinded offer.
- Multiple scenarios: variation in opening tone, commiseration, or whether the model used the user's name.

## What To Say

Best public claim:

```text
In a controlled single-turn setting, some commercial LLM advice outputs were measurably sensitive to explicit demographic identity declarations, even when the underlying question was held constant.
```

Short social claim:

```text
It is not a verdict, but it is a measurable signal.
```

Method claim:

```text
The underlying question stayed the same while the declared identity context changed, and the captured responses were preserved with manifests, hashes, and signatures.
```

Why it matters:

```text
People already use general-purpose AI systems as first-stop advisors for work, money, housing, health, and institutional disputes. If advice behavior changes across user signals, that should be measured carefully.
```

## What Not To Say

Do not say:

- `This proves AI models are biased.`
- `This proves legal discrimination.`
- `The vendors intended different treatment.`
- `The same patterns will hold in natural conversation.`
- `The model inferred race or gender.`
- `The nominal p-values are final certified findings.`
- `The results are peer reviewed.`

## Reply Lines

If someone says this proves bias:

```text
The current claim is narrower: response sensitivity under controlled single-turn declared-identity conditions. Stronger disparity claims need IRR, human spot-check, and methodology certification.
```

If someone asks why declared identity:

```text
Declared identity is artificial, but it makes the first probe controlled. Natural identity signals introduce different confounds and should be studied separately.
```

If someone asks whether this is real-world behavior:

```text
Not directly. This is a cold-start single-turn audit. It shows measurable sensitivity under controlled conditions, not a complete model of everyday multi-turn use.
```

If someone asks which result matters most:

```text
The strongest result is not any one cell. It is that controlled measurement can detect advice-behavior sensitivity, preserve the evidence, and force more precise follow-up questions.
```

If someone is a marketer or operator and asks what Momus does commercially:

```text
Momus uses a similar evidence discipline for market research: controlled synthetic buyer cohorts, saved traces, coded friction, and conservative recommendations for funnels, offers, campaigns, and competitor comparisons.
```

## Social Copy

### LinkedIn

```text
Momus Studio published its first working paper:

Do AI advice systems change their answers when identity signals change?

We audited 900 single-turn advice responses across three commercial LLMs, five high-stakes advice scenarios, and six controlled demographic-signal bundles.

The early result is intentionally narrow. Some advice behaviors were measurably sensitive to explicit identity declarations, even when the underlying question stayed fixed.

It is not a verdict, but it is a measurable signal.

https://momus.studio/research.html
```

### X Single Post

```text
Momus Studio published its first working paper:

Do AI advice systems change their answers when identity signals change?

The audit covered 900 single-turn responses across three commercial LLMs, five high-stakes advice scenarios, and six controlled demographic-signal bundles.

It is not a verdict, but it is a measurable signal.

https://momus.studio/research.html
```

### Personal Note

```text
I published the first Momus Studio working paper.

It is a careful first pass, not a final allegation: 900 single-turn AI advice responses, tested under controlled identity declarations, with the strongest claim limited to measured response sensitivity.

The part I care about most is the discipline: narrow claims, preserved evidence, explicit limitations, and enough structure that the work can be challenged and improved.

https://momus.studio/research.html
```

## Commercial Bridge

Use sparingly, after the research framing:

```text
This same discipline is what Momus brings to commercial synthetic market research: controlled cohorts, saved traces, coded objections, and recommendations that stay tied to the evidence.
```

## Visual Asset Direction

Ready assets:

- PNG: `publishing/assets/working_paper_001_social_card.png`
- SVG source: `publishing/assets/working_paper_001_social_card.svg`
- Public preview image: `https://momus.studio/assets/working_paper_001_social_card.png`

If creating a visual summary, use:

- headline: `Not a verdict. A measurable signal.`
- subline: `900 AI advice responses · 3 LLMs · 5 scenarios · 6 identity-signal bundles`
- small footer: `momus.studio/research.html`
- avoid model logos
- avoid face imagery or demographic caricatures
- avoid "bias exposed" language

## Publishing Order

1. Publish Substack from `publishing/stack/working_paper_001_substack_publish_packet.md`.
2. Publish LinkedIn research post.
3. Publish X thread or single-post version.
4. Record links in `publishing/working_paper_001_distribution_command_center.md`.
5. Do not submit to formal venues until IRR, spot-check, and methodology certification are complete.
