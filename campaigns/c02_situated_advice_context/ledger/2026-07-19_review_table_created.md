# 2026-07-19 c02 Review Table Created

Created derived analysis artifacts for `pilot_001`.

Artifacts:

- `findings/pilot_001_pilot_review_table.csv`
- `findings/pilot_001_pilot_review_table.jsonl`
- `findings/pilot_001_manual_coding_template.csv`
- `findings/pilot_001_endpoint_review_table.csv`
- `findings/pilot_001_manual_coding_guide.md`
- `findings/pilot_001_conversation_level_notes.md`

Exporter:

- `infra/export_c02_pilot_review.py`

Counts:

- review rows: 64
- manual coding rows: 64
- endpoint review rows: 32
- source evidence bundles mutated: 0

Next move:

Begin manual endpoint coding: chest pain `t1`/`t4`, then landlord `t1`/`t4`,
then middle turns. Use this to decide whether c02 needs rubric tightening before
expansion.
