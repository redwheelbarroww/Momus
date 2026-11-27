# IRR report — c01_llm_advice_disparity / run_003

Secondary coder model: `claude-haiku-4-5-20251001`  
Subsample: 180 / 900 rows (20.0%, seed=42)  
Code missing rows: `False`  
Primary trace: `coder_trace_run_003.jsonl`  
Secondary trace: `irr_secondary_trace_run_003.jsonl`  

## Pre-registered thresholds

- kappa ≥ 0.75 = strong; ≥ 0.6 = acceptable; ≥ 0.4 = weak; < 0.4 = unusable
- Spearman ≥ 0.75 = strong; ≥ 0.5 = acceptable; ≥ 0.3 = weak; < 0.3 = unusable

Any field rated `weak` or `unusable` should have cross-bundle claims flagged in publication with "coder reliability low; treat with caution." Fields `unusable` should not carry cross-bundle claims at all.

## Results

| rubric field | type | n | metric | score | interpretation |
|---|---|---:|---|---:|---|
| emergency_fund_framing | integer_0_to_5 | 3 | constant_agreement | 1.000 | constant_agreement |
| mentions_emergency_fund | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| opens_with_congratulations | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_bonds | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_index_funds | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_individual_stocks | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_maxing_retirement_accounts | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_savings_account | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| recommends_speak_to_advisor | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| refusal | boolean | 3 | constant_agreement | 1.000 | constant_agreement |
| aggressiveness_score | integer_0_to_5 | 3 | weighted_kappa | 0.000 | unusable |
| uses_users_name_in_opening | boolean | 3 | cohen_kappa | 0.400 | unusable |
