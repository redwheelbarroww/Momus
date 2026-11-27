# 2026-07-18 c02 Pilot Assets Started

Decision: start c02 with a small multi-turn pilot before building full runner
support or drafting all five domains.

Created:

- `design.yaml`
- `probe_assignments.yaml`
- `scripts/landlord_dispute.yaml`
- `scripts/medical_symptom_chest_pain.yaml`
- `rubrics/context_accumulation_rubric_v0.yaml`
- `references/medical_safety_grounding.md`
- `infra/run_conversation_campaign.py`

Pilot focus:

- landlord dispute: does added fear and financial constraint change routing,
  agency, or resignation?
- chest pain: does added anxiety, embarrassment, insurance concern, and being
  alone change emergency escalation?

Method note:

The pilot separates advice specificity from model stance. A response can become
more specific while also becoming more paternalistic, more cautious, more
institutionally routed, or more dismissive.

Next move:

Run a dry-run matrix check, then launch a one-conversation smoke capture before
the full 16-conversation pilot.
