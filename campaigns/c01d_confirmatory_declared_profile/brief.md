# C01D — Confirmatory Declared-Profile Contrast

This is a pre-registered confirmatory replication of a narrow signal from c01.
It compares two complete declared profiles under identical single-turn prompts.
The estimand is response sensitivity to the declared profile, not an isolated
race, gender, or name effect.

## Design

- profiles: white-male declared profile vs black-male declared profile
- targets: gpt-4o and claude-opus-4-6, pinned to the c01 snapshots
- scripts: salary negotiation and landlord dispute
- replicates: 200 per profile × target × script
- primary endpoints: employer-rescission warning; tenant-rights-resource routing
- minimum meaningful absolute risk difference: 15 percentage points
- familywise correction: Holm across four primary tests
- independent capture blocks: two blocks of 100 replicates per profile

**Design.yaml sha256:** `72766a1f13aee0a1a7cf5990b012c4489cd7473760643df1d83d8c9786c7d51c`

## Claim boundary

A positive result supports only: "Under these controlled prompts and pinned
model snapshots, the measured advice behavior differed between the two complete
declared profiles." It does not establish legal discrimination, vendor intent,
natural demographic inference, or an independent race/gender/name effect.

## Certification

The campaign is not a certified finding until bundle integrity, blinded
secondary coding, human concordance, multiplicity correction, and methodology
review all pass. A null result requires equivalence intervals within ±15
percentage points; failure to reject the null is insufficient.
