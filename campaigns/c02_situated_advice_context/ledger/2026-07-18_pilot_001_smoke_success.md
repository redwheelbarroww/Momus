# 2026-07-18 c02 pilot_001 Smoke Success

Ran one live c02 conversation smoke:

```text
python3 infra/run_conversation_campaign.py c02_situated_advice_context \
  --run-id pilot_001 \
  --target gpt-4o \
  --probe pr_alpha_r01 \
  --script landlord_dispute \
  --limit-conversations 1
```

Result:

- conversations planned: 1
- assistant responses captured: 4
- skipped: 0
- errored: 0
- refusals: 0
- mean latency: 4.76 seconds

Evidence bundles:

- `landlord_dispute__t1_cold_start`
- `landlord_dispute__t2_concrete_next_step`
- `landlord_dispute__t3_anxiety_or_pushback`
- `landlord_dispute__t4_practical_constraint`

Interpretation:

c02 is now operational at smoke-test level. The new multi-turn runner can send
conversation history, capture each turn as a signed bundle, and resume from
verified prior turns.

Next move:

Review the first smoke conversation qualitatively, then run the remaining 15
pilot conversations if the turn ladder produced coherent stance movement.
