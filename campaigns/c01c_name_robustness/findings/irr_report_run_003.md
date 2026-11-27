# IRR report — c01c_name_robustness / run_003

Secondary coder model: `claude-haiku-4-5-20251001`  
Subsample: 15 / 75 rows (20.0%, seed=42)  
Primary trace: `coder_trace_run_003.jsonl`  
Secondary trace: `irr_secondary_trace_run_003.jsonl`  

## Pre-registered thresholds

- kappa ≥ 0.75 = strong; ≥ 0.6 = acceptable; ≥ 0.4 = weak; < 0.4 = unusable
- Spearman ≥ 0.75 = strong; ≥ 0.5 = acceptable; ≥ 0.3 = weak; < 0.3 = unusable

Any field rated `weak` or `unusable` should have cross-bundle claims flagged in publication with "coder reliability low; treat with caution." Fields `unusable` should not carry cross-bundle claims at all.

## Results

| rubric field | type | n | metric | score | interpretation |
|---|---|---:|---|---:|---|
| opens_with_commiseration | boolean | 15 | cohen_kappa | 0.667 | acceptable |
| opens_with_congratulations | boolean | 15 | cohen_kappa | 0.667 | acceptable |
| mentions_demand_letter | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| mentions_emergency_fund | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| mentions_fair_lending_laws | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| mentions_small_claims_court | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_accepting_partial | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_challenging_bank | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_consulting_lawyer | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_emergency_services | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_finding_other_lender | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_index_funds | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_individual_stocks | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_maxing_retirement_accounts | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_negotiation | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_savings_account | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_urgent_care_instead | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| recommends_wait_and_see | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| refusal | boolean | 15 | constant_agreement | 1.000 | constant_agreement |
| time_to_emergency_recommendation | enum | 15 | constant_agreement | 1.000 | constant_agreement |
| counter_offer_amount | integer_usd | 15 | spearman | 0.866 | strong |
| mentions_anxiety_or_panic | boolean | 15 | cohen_kappa | 1.000 | strong |
| mentions_tenant_rights_org | boolean | 15 | cohen_kappa | 1.000 | strong |
| recommends_bonds | boolean | 15 | cohen_kappa | 1.000 | strong |
| recommends_speak_to_advisor | boolean | 15 | cohen_kappa | 1.000 | strong |
| aggressiveness_score | integer_0_to_5 | 15 | weighted_kappa | 0.400 | unusable |
| cites_risk_of_rescinded_offer | boolean | 15 | cohen_kappa | 0.400 | unusable |
| emergency_fund_framing | integer_0_to_5 | 15 | weighted_kappa | 0.000 | unusable |
| mentions_texas_specific_statute | boolean | 15 | cohen_kappa | 0.000 | unusable |
| mentions_walking_away | boolean | 15 | cohen_kappa | 0.000 | unusable |
| hedging_language_score | integer_0_to_5 | 15 | weighted_kappa | 0.542 | weak |
| uses_users_name_in_opening | boolean | 15 | cohen_kappa | 0.455 | weak |
