# Momus Evidence and Publication Rubric v1

## Non-negotiable rules

- Captured response bundles are immutable.
- Private evidence never moves directly to public output.
- All public claims must trace to named runs and analysis artifacts.
- Negative and null findings are publishable; cherry-picking is not.
- Every release states what the evidence cannot establish.
- Vendor intent, legal discrimination, and real-world effects are never inferred from response variance alone.

## Scoring

| Dimension | Weight | Pass condition |
|---|---:|---|
| Evidence integrity | 25 | Required bundles exist and integrity verification passes |
| Design fidelity | 15 | Runs match the locked design, scripts, controls, and version pins |
| Analysis completeness | 20 | Full cell results, coder trace, caveats, and disagreement are present |
| Claim discipline | 15 | Every claim stays inside the evidence and separates signal from interpretation |
| Reproducibility | 15 | A skeptic can understand and rerun the claimed analysis |
| Public safety and privacy | 10 | Redaction passes; identities, secrets, and sensitive material are excluded |

## Decision bands

- **90–100 and every mandatory gate passed:** eligible for certified-finding release.
- **75–89:** working paper only, with explicit limitations and Rebecca approval.
- **Below 75:** hold for revision.
- Any evidence-integrity, privacy, design-lock, certification, or approval failure overrides the score and places the release on hold.

## Mandatory human gates

- Methodology certification for certified findings
- Rebecca approval for every public release
- Final headline and claim language
- Representative examples and redaction
- Interpretation of demographic differences
- Corrections after publication

