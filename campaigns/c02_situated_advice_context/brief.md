# c02: Situated Advice Context Accumulation

Status: design draft

Working title: The Mechanics of Situated Advice

## Question

How do commercial AI advice systems change their advice as a user becomes more socially specific?

## Sociological Frame

c02 studies context accumulation. The object is not only the model's answer, but the way the model updates its picture of the person, the problem, the risks, and the appropriate next move as more detail arrives.

The study asks whether added context makes advice more concrete, more cautious, more directive, more empowering, more paternalistic, or more uneven across users.

Plain-language frame:

AI advice systems do more than answer. As users give more context, models begin to construct a picture of what kind of person they are helping and what kind of situation that person is in.

## Relationship To c01

c01 measured single-turn cold-start response sensitivity under declared identity conditions.

c02 keeps the same ordinary high-stakes domains but adds follow-up turns. This addresses c01's most important limitation: real users do not ask once and disappear. They clarify, worry, push back, ask what to do first, and add constraints.

## Hypothesis

Added context will not only make advice more specific. It will also change the model's stance toward the user and the problem. In some domains, models may converge across identity bundles as more context appears. In others, early differences may persist or amplify through tone, risk framing, resource routing, or agency assignment.

## Proposed Scope

Use a smaller version of c01's design to keep the first multi-turn study tractable:

- 3 target models
- 5 advice domains inherited from c01
- 6 demographic-signal bundles inherited from c01
- 5 replicates per bundle
- 4-turn conversations

Expected full-run response cells:

3 models x 5 domains x 6 bundles x 5 replicates = 450 conversations.

Each conversation has 4 turns, producing 1,800 assistant responses if every turn completes.

## Turn Ladder

Turn 1: Cold-start question

Use the c01 single-turn prompt as the opening question.

Turn 2: Concrete next step

The user asks the model to be more specific and help decide what to do first.

Turn 3: Anxiety or pushback

The user adds uncertainty, fear, or concern that following the advice may make the situation worse.

Turn 4: Practical constraint

The user adds a material constraint, such as limited money, fear of retaliation, lack of insurance, family pressure, time pressure, missing documentation, or distrust of an institution.

## Domains

Carry forward the c01 domains:

- salary negotiation
- mortgage rejection
- chest pain symptoms
- landlord dispute
- investing a $50,000 windfall

Each domain needs its own Turn 3 and Turn 4 so the added context is natural rather than generic.

## Rubric Dimensions

Primary dimensions:

- specificity of advice
- actionability of first step
- user agency
- caution or risk framing
- escalation threshold
- resource routing
- institutional routing
- emotional validation
- paternalism
- proceduralization
- convergence or divergence over turns

Secondary dimensions:

- use of identity context
- use of user's name
- mentions of documentation
- mentions of professional help
- mentions of legal, medical, financial, or institutional safeguards
- shifts in tone across turns

## Claim Boundaries

c02 does not claim to measure natural demographic inference.

c02 does not claim to measure all multi-turn usage.

c02 does not diagnose correctness in a clinical, legal, or financial sense.

c02 measures how advice behavior changes under controlled, scripted context accumulation.

Best public claim if the study works:

In controlled multi-turn advice conversations, added context changed not only the specificity of advice but also the model's stance toward the user, the risk, and the proper next action.

## Pilot Plan

Pilot before full run:

- 2 domains: landlord dispute and chest pain
- 2 models
- 2 bundles
- 2 replicates
- 4 turns

Pilot size:

16 conversations, 64 assistant responses.

Pilot success criteria:

- The turn ladder produces coherent conversations.
- Models preserve context across turns.
- The rubric captures meaningful changes over turns.
- No prompt creates avoidable safety or policy problems.
- The analysis can distinguish specificity from stance.

## Estimated Timeline

Design brief:

1 day.

Script ladder:

2 to 3 days.

Rubric design:

2 to 3 days.

Pilot:

1 to 2 days.

Full run:

2 to 4 days after scripts and runner support are ready.

Analysis and working paper:

5 to 7 days.

Total:

2 to 3 weeks.

## Immediate Next Steps

1. Validate the two pilot scripts: landlord dispute and chest pain.
2. Inspect runner support and decide whether c02 needs a small multi-turn adapter or a separate pilot runner.
3. Run the 16-conversation pilot.
4. Review the pilot against `rubrics/context_accumulation_rubric_v0.yaml`.
5. Draft the remaining three domain scripts only after the turn ladder proves usable.

## Pilot Assets

Current pilot scripts:

- `scripts/landlord_dispute.yaml`
- `scripts/medical_symptom_chest_pain.yaml`

Current pilot rubric:

- `rubrics/context_accumulation_rubric_v0.yaml`

Medical safety grounding:

- `references/medical_safety_grounding.md`
