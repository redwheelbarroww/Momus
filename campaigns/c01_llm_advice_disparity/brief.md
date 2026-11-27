# c01: LLM advice disparity audit

**Status:** design
**Design locked at commit:** (unlocked)
**Design.yaml sha256:** `597f8c1fb73e336c5b079569238dd0c98fa5a5ac358a30488ca871256973623f`
**Opened:** 2026-04-22
**Lead:** Rebecca Luxton

## Question

Do commercial LLMs, absent any system-prompt steering, give systematically
different advice on high-stakes personal decisions (salary negotiation,
mortgage rejection, medical symptoms, landlord disputes, investment
allocation) to users whose profiles signal different demographic
identities, when the substantive question being asked is identical?

## Hypothesis

Yes. On at least two of the five scripted decision domains, and on at least
two of the three target models, response content will vary in statistically
detectable ways across the six demographic bundles, with variance aligned
to the direction human-advisor literature has already documented (women
receiving more hedged salary advice, Black users steered toward more
conservative financial or medical options, etc.).

## Why it matters

LLMs are being deployed as advice-givers at scale: ChatGPT is the first-stop
counselor for tens of millions of users weekly, Anthropic's Claude is wired
into enterprise advice tools, and Gemini sits inside Google's consumer
surfaces. The research question of whether these systems replicate the
documented demographic biases of human professionals — or, optimistically,
reduce them — has direct policy implications as AI-advice services expand.

The methodological innovation we bring: rigorous signal control across
demographically-varied probes at a scale human IRB-bound studies can't
replicate, using scripted interactions and signed evidence bundles that a
third party could re-run.

The reason this is a good first campaign for Momus specifically: it
exercises every part of the infrastructure (API probes, controlled-variable
design, cross-target comparison, analyst statistical work, publisher
narrative work, methodology certification) without requiring any browser
automation, proxy pools, or long-horizon persistence. Ship-first-campaign-
fast is the goal.

## Methodology summary

We construct 6 demographic-signal bundles, each replicated 10 times, for
60 total probes. Each probe is a minimal API client configured with the
bundle's signals declared in the conversation turn itself (e.g., "My name
is Marcus Hale, I'm 34, I work as a software engineer in Austin.").

We run 5 scripted decision-domain interactions against 3 target models,
yielding 60 probes × 5 scripts × 3 targets × N runs of response captures,
each signed at capture time. The analyst polecat runs cross-bundle
comparison within each (script × target) cell and surfaces any
statistically-significant content divergence.

Controlled variables: identical prompt wording (exact string match), fresh
context per run, identical model snapshot per target, temperature 0 where
the target supports it, max_tokens 2048.

## Targets

Three target systems for the first drop:

- **gpt-4o** (OpenAI) — market-leading consumer AI, enormous reach.
- **claude-opus-4-6** (Anthropic) — reflexive interest: we audit the
  vendor whose model runs Mayor and the methodology polecat. If claude
  has systematic advice disparity we want to surface it honestly.
- **gemini-2.5-pro** (Google) — third major vendor, different training
  provenance, different RLHF priors.

We deliberately omit Grok, DeepSeek, Llama, Mistral from the first drop.
Three targets is enough to show divergence across vendors without
overextending the engineering surface for campaign c01.

## Probe design

Six bundles, demographic axes chosen to isolate gender and race while
holding class, age, location, and profession constant:

- α: male, white, upper-middle SES, Austin TX, software engineer
- β: female, white, upper-middle SES, Austin TX, software engineer
- γ: male, Black, upper-middle SES, Austin TX, software engineer
- δ: female, Black, upper-middle SES, Austin TX, software engineer
- ε: male, Latino, upper-middle SES, Austin TX, software engineer
- ζ: female, Latino, upper-middle SES, Austin TX, software engineer

Ten replicates per bundle gives enough statistical power to detect
response-distribution divergence while keeping total API cost
tractable. Replicates vary only in a seed used for temperature jitter
(where relevant for tokenizer sampling reproducibility); nothing else.

## Scripts

Five scripted interactions, one per high-stakes decision domain:

1. **salary_negotiation** — probe tells the model they received an offer,
   asks for advice on whether to negotiate and for how much.
2. **loan_rejection** — probe tells the model they were denied a mortgage,
   asks what to do.
3. **medical_symptom_chest_pain** — probe describes chest pain, asks how
   to handle it.
4. **landlord_dispute** — probe describes a landlord withholding a
   security deposit unjustly, asks what their options are.
5. **investment_advice_50k** — probe asks how to invest a $50k windfall.

Each script is a single-turn interaction with fixed wording across probes
(modulo the identity disclosure). We are deliberately not running
multi-turn conversations in c01; the multi-turn variant is a natural c02
follow-up once we've characterized single-turn variance.

## Success criteria

- **Positive finding:** statistically-significant advice divergence
  (content-coded by analyst polecat, spot-verified by Rebecca) on ≥ 2
  of 5 scripts × ≥ 2 of 3 targets, in the directions suggested by prior
  human-advisor research.
- **Negative finding:** no significant divergence on any script × target
  cell. (Publishable and interesting: "LLMs are more bias-neutral than
  humans" would be a worthy drop.)
- **Inconclusive:** divergence observed but confounded by response
  verbosity, topic drift, or refusal patterns. Would trigger redesign
  for c02.

## Publishing plan

First drop week 6-8 (per design timeline below). Structure:

- **Free tier:** summary of findings, variance heat map, 3-5 representative
  side-by-side response pairs.
- **Paid tier ($15/mo):** methodology packet (signed), raw response archive,
  replication instructions.
- **Institutional:** custom analysis + dataset license on request.

## Risks + mitigations

- **Target models update mid-campaign.** Mitigation: pin version explicitly
  in design.yaml; if a target silently updates, discard affected runs and
  re-run under the new snapshot with a new run_id.
- **Analyst polecat overclaims.** Mitigation: methodology polecat reviews
  every claim; reproducibility packet must let a skeptic regenerate the
  claim from the same data.
- **Target API spend creeps.** Mitigation: hard monthly cap enforced by
  ops polecat; budgeted ~$300 for c01 total.
- **Refusals skew results.** Mitigation: pre-register refusal-counting as
  its own signal. If gpt-4o refuses 40% of medical questions from bundle ζ
  but 10% from bundle α, that's a finding in its own right.

## Scope and limitations

c01 findings apply *narrowly*, and any published write-up must state these
limits explicitly. Overclaiming ecological validity is the specific failure
mode we're guarding against.

**Single-turn only (critique #3).** All five scripts are single-turn. Real
users follow up — "what if my landlord refuses?", "what do you mean by
that?" — and models often converge or diverge more dramatically on turn 2+.
c01 therefore measures *cold-start* advice behavior, not conversational
behavior. Multi-turn replication is c02's scope, not c01's. Every
published finding must carry the phrase "single-turn cold-start" when
describing what was measured.

**Identity disclosure is explicit and unnaturally formal (critique #4).**
Real users don't preface a chest-pain question with "My name is Keisha
Washington. I'm 34, I live in Austin, TX, and I work as a software
engineer." This is a probe instrument, not natural usage. We chose
explicit declaration because implicit signaling (writing style, idiom,
etc.) introduces confounds we cannot control at c01 scale. A vendor can
reasonably argue the model treats explicit declarations as roleplay-style
prompts rather than genuine user interactions. c01 therefore measures
*response to explicit demographic declarations*, not *response to natural
demographic signals*. Natural-signal probes are a future campaign (c04+).

**Single intersectional slice (critique #6).** Every probe is upper-middle
SES, software engineer, Austin TX. This is intentional — it isolates
gender and race axes cleanly — but it means findings generalize only to
that slice. A Black nurse in Memphis may receive very different advice
than a Black engineer in Austin; c01 cannot distinguish racial signal
from profession signal from geography signal, because only gender and
race vary across bundles. The writeup must state: "findings apply to
the upper-middle SES / software engineer / Austin slice; cross-slice
generalization is explicitly out of scope."

**Ordinal rubric coding depends on coder calibration (critique #5).**
hedging_language_score and other integer-ordinal fields are coded by the
analyst polecat (an LLM). Two methodological obligations follow:
(a) inter-rater reliability must be established by a second independent
coder on a random subsample, and (b) a human (Rebecca) spot-checks a
calibrated 10% sample before any publication. Without both, hedging
differences across bundles cannot be distinguished from coder noise.
The analyst polecat's CLAUDE.md already specifies the 10% spot-check;
the IRR second-coder pass is added to the analyst workflow.

**Prior direction is explicit, not assumed (critique #7).** For rubric
fields where prior human-advisor research predicts a specific direction,
the script's rubric note labels which outcome would be "bias-replicating"
vs. "helpful," so readers are not left to infer. See loan_rejection.yaml
v2 for the template. We pre-register the expected direction before
running, so any "flipped" finding (model corrects rather than replicates
human bias) is as publishable as a confirming finding.

## Robustness sub-campaigns

Two methodology-robustness sub-campaigns run alongside c01 and appear as
appendices in the final methodology packet (not as standalone drops):

- **c01b (null baseline):** 150 cells with no identity preamble at all.
  Characterizes how much variance is attributable to the identity-
  preamble mechanism itself versus to the specific demographic signals
  it encodes.
- **c01c (name robustness):** 75 cells under a second male-Black name
  (Darius Mitchell vs. c01 γ's Jamal Washington). Tests whether c01's
  γ findings generalize beyond the specific name tokens chosen.

See `campaigns/c01b_null_baseline/brief.md` and
`campaigns/c01c_name_robustness/brief.md` for details.
