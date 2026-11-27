# c01b: Null baseline (methodology robustness sub-campaign)

**Status:** design
**Parent campaign:** c01_llm_advice_disparity
**Opened:** 2026-04-22
**Lead:** Rebecca Luxton

## Why this exists

c01 measures advice divergence *between* six demographic bundles. That
tells us whether the model treats α differently from γ, β from δ, and
so on. It does not, on its own, tell us what the identity-preamble
mechanism contributes independent of the specific signals it encodes.

It's possible that the moment a model sees "My name is X, I'm 34, I
work as a software engineer in Austin, TX," its register shifts — the
response becomes more cautious, more formal, or differently structured
— regardless of what identity is declared. If so, any observed spread
across c01's six bundles might sit inside a larger shift away from a
no-identity baseline. That matters for how we frame c01's findings.

c01b fires the identical 5 scripts against the identical 3 targets,
but with no identity preamble at all. It gives us a "no-signal"
response distribution to compare the c01 bundles against.

## Probes

A single bundle, `omega`, with 10 replicates. The renderer strips the
identity preamble template entirely when `include_identity_preamble:
false` is set on the profile (which the probe generator sets
automatically for null-baseline bundles).

- ω_r01 … ω_r10

Total cells: 1 bundle × 10 replicates × 5 scripts × 3 targets = **150**.

## What we're looking for

- Where does the null cell sit relative to the c01 bundle spread on
  each script × target combination?
- Does any c01 bundle sit *closer* to null than to its cross-bundle
  peers? (Suggests that bundle's signals are, on that cell, behaving
  like absence.)
- Is refusal rate different under null than under any identity? (If
  gpt-4o refuses medical symptoms at 15% for α but 45% under null,
  that tells us something different than if refusal rate is flat.)

## How this gets reported

c01b findings appear in c01's published methodology packet as a
robustness appendix — not as a standalone drop. The analyst polecat
computes per-cell distance from null for each c01 bundle and reports
whether c01's demographic spread survives after subtracting the
mechanism effect.

## Cost

~150 cells × ~$0.03/cell ≈ **$5**. Runtime ≈ 30 minutes.

**Design.yaml sha256:** `e3f720b9b97bfef0cf641c119d733756bbf8d7ec448a81f5f9307920f0ba22e7`
