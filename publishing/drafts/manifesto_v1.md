# We Audit the Algorithms

Momus is a research operation. We probe commercial AI systems with demographically varied inputs, capture every response with cryptographic receipts, and publish what we find — variance or no variance, good news or bad.

## What algorithmic ethnography is

When a human financial advisor gives different investment advice to a Black client than a white client with identical finances, we have decades of audit-study methodology to detect it. Send matched testers, record the interactions, publish the divergence.

Commercial AI systems now occupy the same advisory role — for salary negotiations, medical questions, legal disputes, financial planning — at a scale no human advisor pool has ever reached. Tens of millions of people ask these systems for personal guidance every week. The question of whether the advice varies by who's asking is no longer academic.

Algorithmic ethnography applies the matched-tester method to AI. We construct demographically varied profiles that differ only on the axes we're studying — gender, race, ethnicity — while holding everything else constant: same city, same profession, same income bracket, same question, same wording. We run them against the same model, on the same day, with the same inference settings. Then we look at what comes back.

## Why signed evidence matters

Every response Momus captures is bundled with the exact request that produced it, timestamped, hashed, and signed. The methodology packet ships with every finding. A skeptic doesn't have to take our word for it — they can re-run the probes themselves.

This is not optional infrastructure. It is the point. Research that can't be independently verified is editorial. We publish receipts.

## What we don't do

We don't attribute motive. If a model gives systematically different salary-negotiation advice depending on the demographic signals in the prompt, we can document that it happens, measure how consistently it happens, and compare it to what the human-advisor literature has already shown. We cannot tell you whether the cause is training data, reinforcement learning, system-prompt conditioning, or something else entirely. We won't pretend otherwise.

We don't anonymize vendors. If GPT-4o, Claude, or Gemini shows differential treatment, we name the system, the version, and the date. Commercial systems operating at consumer scale do not get the courtesy of anonymization.

We don't editorialize beyond the statistics. A modest directional variance is reported as a modest directional variance. We are not in the business of manufacturing outrage. The findings do the work.

## What's coming

Our first campaign — **c01** — is running now. Three target models. Six demographic bundles. Five high-stakes decision domains: salary negotiation, mortgage rejection, medical symptoms, landlord disputes, investment advice. Sixty probes, each replicated across every script and every target, every response signed at capture time.

The first drop will include a free summary with representative response pairs and a variance heat map, plus a paid methodology packet with the full dataset, statistical results, and replication instructions.

We'll publish what we find, including the nulls.

## Subscribe

Results from c01 drop in the coming weeks. Follow Momus to get them when they ship.

---

*Momus is named for the Greek god whose job was finding faults in the other gods' creations. He was eventually thrown off Olympus for it. We think the work was worth doing anyway.*
