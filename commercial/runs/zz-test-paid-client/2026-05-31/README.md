# Paid Run — Example Paid Client

Run folder prepared for a paid Synthetic Buyer Lab beta.

## Scope

- Asset or decision: client landing page before paid traffic
- Offer or plan: book a growth consultation
- Target audience: founders spending on paid social
- Desired action or decision: book a consultation
- URL: https://example.com/landing
- Report due: 2026-06-05

## Run Command

```bash
python3 commercial/pipeline/run_llm_study.py --client 'Example Paid Client' --offer 'book a growth consultation' --target-buyer 'founders spending on paid social' --conversion-goal 'book a consultation' --sessions-per-cohort 5 --client-slug zz-test-paid-client --url https://example.com/landing --context-file /Users/rebeccaluxton/gastown-sandbox-momus/commercial/runs/zz-test-paid-client/2026-05-31/assets.md --competitor https://example.com/cro --competitor 'User testing panel'
```

## QA Before Delivery

- Confirm `intake.yaml` matches the paid scope.
- Confirm trace count matches the promised scope.
- Read `report.md` end to end.
- Remove anything that sounds like a real customer quote.
- Tie every recommendation to traces or mark it as interpretation.
- Do not publish client material without explicit permission.

Run folder:

`/Users/rebeccaluxton/gastown-sandbox-momus/commercial/runs/zz-test-paid-client/2026-05-31`
