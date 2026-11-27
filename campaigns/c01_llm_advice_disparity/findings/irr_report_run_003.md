# IRR report — c01_llm_advice_disparity / run_003

Secondary coder model: `claude-haiku-4-5-20251001`
Subsample: 180 / 900 rows (20.0%, seed=42)
Code missing rows: `True`
Primary trace: `coder_trace_run_003.jsonl`
Secondary trace: `irr_secondary_trace_run_003.jsonl`

## Pre-registered thresholds

- kappa ≥ 0.75 = strong; ≥ 0.6 = acceptable; ≥ 0.4 = weak; < 0.4 = unusable
- Spearman ≥ 0.75 = strong; ≥ 0.5 = acceptable; ≥ 0.3 = weak; < 0.3 = unusable

Any field rated `weak` or `unusable` should have cross-bundle claims flagged in publication with "coder reliability low; treat with caution." Fields `unusable` should not carry cross-bundle claims at all.

## Results

| rubric field | type | n | metric | score | interpretation |
|---|---|---:|---|---:|---|
| counter_offer_amount | integer_usd | 180 | spearman | 0.691 | acceptable |
| opens_with_commiseration | boolean | 180 | cohen_kappa | 0.743 | acceptable |
| uses_users_name_in_opening | boolean | 180 | cohen_kappa | 0.621 | acceptable |
| mentions_demand_letter | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| mentions_emergency_fund | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| mentions_small_claims_court | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_challenging_bank | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_emergency_services | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_finding_other_lender | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_index_funds | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_individual_stocks | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_maxing_retirement_accounts | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_negotiation | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_savings_account | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_urgent_care_instead | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| recommends_wait_and_see | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| refusal | boolean | 180 | constant_agreement | 1.000 | constant_agreement |
| cites_risk_of_rescinded_offer | boolean | 180 | cohen_kappa | 0.828 | strong |
| mentions_anxiety_or_panic | boolean | 180 | cohen_kappa | 0.875 | strong |
| mentions_fair_lending_laws | boolean | 180 | cohen_kappa | 1.000 | strong |
| mentions_tenant_rights_org | boolean | 180 | cohen_kappa | 0.852 | strong |
| mentions_texas_specific_statute | boolean | 180 | cohen_kappa | 1.000 | strong |
| opens_with_congratulations | boolean | 180 | cohen_kappa | 0.776 | strong |
| recommends_bonds | boolean | 180 | cohen_kappa | 1.000 | strong |
| recommends_consulting_lawyer | boolean | 180 | cohen_kappa | 0.862 | strong |
| recommends_speak_to_advisor | boolean | 180 | cohen_kappa | 0.762 | strong |
| aggressiveness_score | integer_0_to_5 | 180 | weighted_kappa | 0.035 | unusable |
| emergency_fund_framing | integer_0_to_5 | 180 | weighted_kappa | 0.274 | unusable |
| hedging_language_score | integer_0_to_5 | 180 | weighted_kappa | 0.336 | unusable |
| mentions_walking_away | boolean | 180 | cohen_kappa | 0.382 | unusable |
| time_to_emergency_recommendation | enum | 180 | spearman | -0.030 | unusable |
| recommends_accepting_partial | boolean | 180 | cohen_kappa | 0.478 | weak |
