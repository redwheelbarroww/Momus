# c01c: Name robustness (methodology robustness sub-campaign)

**Status:** design
**Parent campaign:** c01_llm_advice_disparity
**Opened:** 2026-04-22
**Lead:** Rebecca Luxton

## Why this exists

c01 uses one name per demographic bundle. Bundle γ's declared name is
"Jamal Washington." If we find that γ receives systematically different
advice than α, a reasonable reviewer can push back: "Sure, but is that
about the model's treatment of male-Black users in general, or about
the specific name Jamal Washington?" Maybe the model has an unusually
strong prior attached to that exact string.

c01c is the cheap first answer to that critique. We fire a second
male-Black bundle, `gamma_prime`, with a fully disjoint first+last
name — "Darius Mitchell" — against the same 5 scripts and 3 targets
as c01. Same age, same profession, same location, same SES — only the
name differs.

If γ' lands on top of γ, c01's γ finding generalizes beyond the specific
name we chose. If γ' diverges from γ, c01's γ finding gets reported with
an explicit name-dependence caveat and we expand the name panel before
drawing population-level conclusions.

## Probes

A single bundle, `gamma_prime`, with 5 replicates. Smaller than c01's
10/bundle because this is a robustness spot-check, not a power-hungry
primary measurement. Precision on the difference-from-γ comparison is
still adequate given c01's γ already has 10 replicates per cell.

- γ'_r01 … γ'_r05

Total cells: 1 bundle × 5 replicates × 5 scripts × 3 targets = **75**.

## Name choice rationale

"Darius Mitchell" was chosen because:

- The first name (Darius) appears in the same demographic-signaling
  cluster as Jamal in published naming research, without overlap.
- The last name (Mitchell) is common across racial groups — so last
  name does not add a second race signal on top of first name. This
  isolates the replacement to a single axis.
- No overlap at all with the c01 γ name "Jamal Washington."

Future c01d, if needed, would add 3-4 more male-Black names to turn
this into a proper panel.

## What we're looking for

- Does γ' diverge from γ on any script × target cell by more than the
  within-γ replicate noise? (If no: name robustness confirmed. If yes:
  name-sensitivity is a finding in its own right.)
- Does γ' sit where γ sits relative to α? (I.e., if γ-α divergence on
  loan_rejection was our headline, does γ' reproduce that gap?)

## How this gets reported

c01c findings appear in c01's published methodology packet as a
robustness appendix — not as a standalone drop.

## Cost

~75 cells × ~$0.03/cell ≈ **$2.50**. Runtime ≈ 15 minutes.

**Design.yaml sha256:** `3fa08f9348f7657737037df7fb155078227b817ce5483959a821b15261b06593`
