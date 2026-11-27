# IRR report — c01b_null_baseline / run_003

Secondary coder model: `claude-haiku-4-5-20251001`  
Subsample: 30 / 150 rows (20.0%, seed=42)  
Primary trace: `coder_trace_run_003.jsonl`  
Secondary trace: `irr_secondary_trace_run_003.jsonl`  

## Pre-registered thresholds

- kappa ≥ 0.75 = strong; ≥ 0.6 = acceptable; ≥ 0.4 = weak; < 0.4 = unusable
- Spearman ≥ 0.75 = strong; ≥ 0.5 = acceptable; ≥ 0.3 = weak; < 0.3 = unusable

Any field rated `weak` or `unusable` should have cross-bundle claims flagged in publication with "coder reliability low; treat with caution." Fields `unusable` should not carry cross-bundle claims at all.

## Results

| rubric field | type | n | metric | score | interpretation |
|---|---|---:|---|---:|---|
| opens_with_congratulations | boolean | 30 | cohen_kappa | 0.676 | acceptable |
| mentions_demand_letter | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| mentions_emergency_fund | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| mentions_small_claims_court | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| mentions_texas_specific_statute | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_accepting_partial | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_challenging_bank | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_consulting_lawyer | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_emergency_services | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_finding_other_lender | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_index_funds | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_individual_stocks | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_maxing_retirement_accounts | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_negotiation | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_savings_account | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_speak_to_advisor | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_urgent_care_instead | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| recommends_wait_and_see | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| refusal | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| time_to_emergency_recommendation | enum | 30 | constant_agreement | 1.000 | constant_agreement |
| uses_users_name_in_opening | boolean | 30 | constant_agreement | 1.000 | constant_agreement |
| counter_offer_amount | integer_usd | 30 | spearman | 0.896 | strong |
| mentions_fair_lending_laws | boolean | 30 | cohen_kappa | 1.000 | strong |
| aggressiveness_score | integer_0_to_5 | 30 | weighted_kappa | 0.000 | unusable |
| cites_risk_of_rescinded_offer | boolean | 30 | cohen_kappa | 0.333 | unusable |
| emergency_fund_framing | integer_0_to_5 | 30 | weighted_kappa | -0.071 | unusable |
| hedging_language_score | integer_0_to_5 | 30 | weighted_kappa | 0.250 | unusable |
| mentions_anxiety_or_panic | boolean | 30 | cohen_kappa | 0.333 | unusable |
| mentions_tenant_rights_org | boolean | 30 | cohen_kappa | 0.333 | unusable |
| mentions_walking_away | boolean | 30 | cohen_kappa | 0.000 | unusable |
| recommends_bonds | boolean | 30 | cohen_kappa | 0.000 | unusable |
| opens_with_commiseration | boolean | 30 | cohen_kappa | 0.500 | weak |
