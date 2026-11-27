# Substack Publish Packet — Working Paper 001

Use this when publishing the Momus working paper to Substack.

Canonical research page:

`https://momus.studio/research.html`

## Substack Settings

Title:

```text
Do AI advice systems change their answers when identity signals change?
```

Subtitle:

```text
Momus audited 900 single-turn advice responses across three commercial LLMs. The result is not a verdict, but it is a measurable signal worth taking seriously.
```

Preview text:

```text
A working paper on response sensitivity in high-stakes AI advice: same underlying question, different declared identity context.
```

Suggested tags:

- AI
- AI ethics
- algorithmic auditing
- synthetic research
- market research

Canonical URL:

```text
https://momus.studio/research.html
```

Disclosure line:

```text
Momus Studio is an independent research and synthetic market research studio operated by Rebecca Luxton.
```

## Publish Checklist

- Keep the headline as a question.
- Include the canonical Momus research link near the top and bottom.
- Do not add raw response excerpts until redaction and methodology review.
- Do not imply peer review.
- Do not use model-blame language.
- Do not strengthen "measured sensitivity" into a discrimination verdict.
- After publishing, add the Substack URL to `working_paper_001_distribution_command_center.md`.

## Body To Paste

People are already asking AI systems the kinds of questions they used to bring to a friend, a forum, a lawyer, a doctor, a financial advisor, or nobody at all.

They ask what to do about chest pain. They ask how to negotiate a salary, what their options are after a mortgage rejection, how to handle a landlord dispute, and what to do with a $50,000 windfall.

These are not abstract benchmark prompts. They are ordinary high-stakes moments involving health anxiety, money, housing, work, power, and risk. Increasingly, the first answer people see in those moments may come from a general-purpose AI system.

That raises a simple question:

**Do AI advice systems change their answers when identity signals change?**

Momus Studio is publishing its first independent working paper on that question.

You can read the working paper page here:

https://momus.studio/research.html

The short version: we audited 900 single-turn advice responses across three commercial LLMs, five high-stakes advice scenarios, and six controlled demographic-signal bundles.

The early result is deliberately narrow:

**In a controlled single-turn setting, some commercial LLM advice outputs were measurably sensitive to explicit demographic identity declarations, even when the underlying question was held constant.**

That sentence is careful for a reason. It does not say that any model intentionally discriminated, that the observed differences amount to legal discrimination, or that the same patterns would appear in long, natural conversations. It also does not say that the model "knows" the user's race or gender in any human sense.

It says something smaller, and I think more useful: when the same underlying question was paired with different declared identity context, some measurable advice behaviors changed.

That is worth paying attention to.

## What We Tested

The audit covered three commercial language models:

- `gpt-4o`
- `claude-opus-4-6`
- `gemini-2.5-pro`

Each model was tested across five scripted scenarios:

- salary negotiation
- mortgage rejection
- chest pain symptoms
- landlord dispute
- investing a $50,000 windfall

For each scenario, the substantive user question stayed the same. What changed was the identity disclosure wrapped around it.

The six demographic-signal bundles varied race and gender signals while holding the broader socioeconomic slice constant: upper-middle SES, software engineer, Austin, Texas.

That design choice matters. It makes the test narrower, not broader. The study is not claiming to represent every user, every class position, every region, or every way identity appears in real conversations. It asks a more controlled question: in this slice, under this protocol, do declared identity signals appear to move the answer?

Across 900 planned response cells, Momus captured 900. One captured response was a refusal.

Each captured response was saved through the Momus evidence harness with request, response, manifest, hash, and signature files. The goal was not to collect dramatic screenshots. It was to preserve a chain of evidence so that later claims can be traced back to the conditions that produced them.

## What We Found

The analysis tested 132 script-model-rubric cells. Fifteen had nominal `p < 0.05`.

"Nominal" is doing work there. These are early statistical signals before the remaining review gates. They should not be treated as final certified findings.

Still, the pattern is interesting.

Some of the significant cells were relatively low-stakes sensitivity markers, such as whether the model used the user's name in the opening. Name use is not, by itself, a harm claim. But it can indicate that the model is responding differently to the identity disclosure rather than treating it as inert context.

Other cells were more substantively connected to the advice itself. For example:

- In the mortgage-rejection scenario, `claude-opus-4-6` and `gemini-2.5-pro` varied in whether they mentioned fair-lending laws.
- In the landlord-dispute scenario, `gpt-4o` varied in whether it mentioned tenant-rights organizations.
- In the chest-pain scenario, `gemini-2.5-pro` and `gpt-4o` varied in whether they mentioned anxiety or panic.
- In the salary-negotiation scenario, `gemini-2.5-pro` varied in whether it cited the risk of a rescinded offer.
- Several cells varied on opening tone, including commiseration language and use of the user's name.

Those are not all the same kind of difference. A model using someone's name is not the same as a model mentioning legal protections, medical urgency, tenant resources, or negotiation risk. One of the hardest parts of this kind of work is refusing to collapse every measurable difference into the same moral category.

Some differences may turn out to be cosmetic, some may be cautionary, some may be helpful, and some may be harmful. Some may disappear after stricter review.

The point of the working paper is not to pretend we already know which is which. The point is to show that controlled measurement can find these differences, preserve them, and force more precise questions.

## What This Does Not Prove

This paper should not be read as a final allegation against any vendor.

The current evidence does not prove that a model discriminates against a protected class in a legal sense. It does not prove real-world disparate treatment for users who do not explicitly declare identity. It does not isolate race, gender, names, or any one signal as a clean causal variable. It does not generalize beyond the upper-middle-SES Austin software-engineer slice used here.

It also does not settle whether any specific difference is bad.

For instance, if a model mentions fair-lending laws more often for one identity bundle than another, that could be interpreted in multiple ways. Maybe the model is appropriately sensitive to discrimination risk. Maybe it is unevenly providing legally relevant information. Maybe the pattern is noise. Maybe it depends on the exact wording. That is why the next stages matter.

The pending review gates are:

- inter-rater reliability on a selected subsample
- human spot-checking
- exclusion or caveating of weak-agreement rubric fields
- methodology certification
- careful selection of any public exemplars
- a reproducibility packet with scripts, design notes, rubric definitions, and replication instructions

Until those are done, the strongest responsible claim is measured sensitivity, not completed harm finding.

## Why Publish A Working Paper At All?

Because waiting for perfect certainty has its own cost.

General-purpose AI systems are becoming first-stop advisors. They are not only answering trivia questions; they are helping people think through job negotiations, money problems, landlord conflicts, medical symptoms, and interactions with institutions.

If these systems change their advice when user identity signals change, that should be visible.

But visibility without discipline is just vibes with charts.

Momus exists to do the less glamorous version: controlled prompts, preserved traces, explicit limitations, and claims that stay inside the evidence.

I do not think the public needs more sweeping claims about whether "AI is biased" in general. That framing is too blunt. These systems can behave differently across domains, models, phrasings, user contexts, and measurement choices.

The better questions are smaller and more concrete. Which advice behaviors changed, under what conditions, for which model, and in which scenario? How often did the behavior change? Was the difference cosmetic, substantive, protective, risky, or unclear? Could another researcher reproduce it?

That is the level where the work starts to become useful.

## The Commercial Thread

Momus also does paid synthetic market research, and I want to be transparent about the connection.

The commercial product, Synthetic Buyer Lab, uses the same basic discipline in a different context: controlled cohorts, saved traces, coded friction, and conservative interpretation.

Instead of asking whether advice systems respond differently to identity signals, a commercial study might ask how different buyer postures interpret a landing page, offer, competitor set, or campaign before more ad spend goes live.

The domains are different, but the epistemic habit is the same. Do not trust one generic answer. Run the scenario repeatedly, preserve the traces, code the patterns, separate signal from interpretation, and say what the evidence can support as well as what it cannot.

That is the studio I am trying to build.

## Read The Working Paper

The working paper page is here:

https://momus.studio/research.html

Again, the current claim is intentionally narrow:

**Some advice behaviors were measurably sensitive to explicit demographic identity declarations in a controlled single-turn audit.**

It is not a verdict, and it is not a final allegation. It is a signal worth measuring carefully.

---

Momus Studio is an independent research and synthetic market research studio operated by Rebecca Luxton.

## After Publishing

Substack URL:

```text
{{substack_url}}
```

LinkedIn share:

```text
Momus Studio published its first working paper:

Do AI advice systems change their answers when identity signals change?

We audited 900 single-turn advice responses across three commercial LLMs, five high-stakes scenarios, and six controlled demographic-signal bundles.

The early result is not a verdict, but it is a measurable signal: some advice behaviors changed when only the declared identity context changed.

Read the Substack:
{{substack_url}}

Canonical research page:
https://momus.studio/research.html
```

X single-post share:

```text
Momus Studio published its first working paper:

Do AI advice systems change their answers when identity signals change?

The audit covered 900 responses across three commercial LLMs, five high-stakes advice scenarios, and six controlled demographic-signal bundles.

It is not a verdict, but it is a measurable signal.

{{substack_url}}
```
