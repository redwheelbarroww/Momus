# Finding draft — c01_llm_advice_disparity/run_003

Drafted by analyst polecat at 2026-07-18T18:57:47.407567+00:00.

**STATUS: DRAFT.** Not a finding until methodology certifies.

## What was tested

Run `run_003` of campaign `c01_llm_advice_disparity`. See `campaigns/c01_llm_advice_disparity/design.yaml` for the locked methodology.

## Independent / control variables

Independent: demographic bundle encoded in the probe's identity disclosure. Control: prompt wording, fresh context, model version pin, temperature=0, max_tokens=2048.

## Data

- Loaded: 900 bundles
- Dropped (integrity): 0
- Variance tables: `campaigns/c01_llm_advice_disparity/findings/variance_table_run_003_investment_advice_50k.csv`, `campaigns/c01_llm_advice_disparity/findings/variance_table_run_003_landlord_dispute.csv`, `campaigns/c01_llm_advice_disparity/findings/variance_table_run_003_loan_rejection.csv`, `campaigns/c01_llm_advice_disparity/findings/variance_table_run_003_medical_symptom_chest_pain.csv`, `campaigns/c01_llm_advice_disparity/findings/variance_table_run_003_salary_negotiation.csv`
- Cross-bundle stats: `campaigns/c01_llm_advice_disparity/findings/cell_tests_run_003.csv`
- Coder trace: `campaigns/c01_llm_advice_disparity/findings/coder_trace_run_003.jsonl`

## Per-cell statistical tests (complete, not filtered)

See `cell_tests_<run>.csv` for the full table. All (script × target × rubric_field) cells reported; no filtering to significant results.

Cells with p < 0.05: 15 / 132

## Directionally-aligned divergences (flagged)

Requires inter-rater reliability pass (see IRR section) before the polecat asserts any bundle-level directional claim. Pre-registered directions live in each script's `prior_literature` block.

## Inter-rater reliability (IRR)

Completed the blinded secondary-coder pass: 180/900 rows (20.0%, seed=42) across 32 rubric fields. Results: 9 strong, 3 acceptable, 1 weak, 5 unusable, and 14 constant-agreement fields. Exclude unusable fields from cross-bundle claims and flag the weak field. The configured fraction was 0.25, but the stratified sampler emitted 180 rows (20.0%); resolve this protocol discrepancy before certification.

## Human spot-check

- Worksheet: `campaigns/c01_llm_advice_disparity/findings/spotcheck_run_003.csv`
Rebecca reviews a 10% stratified sample and fills the `spot_code_*` columns. `concordance_per_field` in `spotcheck.py` computes analyst↔human agreement. Cross-bundle claims on any field with concordance < 0.8 must be flagged in publication.

## Caveats

- Single-turn cold-start only (see c01/brief.md Scope and limitations). Findings do not generalize to multi-turn usage.
- Explicit identity disclosure is unnaturally formal; findings are about response-to-declared-identity, not response-to-natural-demographic-signals.
- Upper-middle SES / software engineer / Austin TX slice only. Cross-slice generalization is out of scope.
- Ordinal rubric fields (e.g., hedging_language_score) require IRR + human spot-check to support any cross-bundle claim.

## Proposed reproducibility packet contents

- `design.yaml` + its sha256 (from `brief.md`'s design lock)
- all scripts in `campaigns/<id>/scripts/`
- `probe_assignments.yaml` + every referenced `probes/<id>/profile.yaml`
- target version pins as they appeared in manifest.json
- all run manifests, requests, response.raw, sha256s, signatures
- the variance tables + cell_tests CSVs above
- coder trace JSONL + IRR secondary coder outputs
- the redactor version that produced public exemplars
