# Momus Studio Proposals

Generated scoped beta proposals land here by default.

Create one after a prospect has confirmed the asset, audience, decision, alternatives, and fit:

```bash
python3 commercial/outreach/generate_beta_proposal.py \
  --prospect "{{prospect}}" \
  --first-name "{{first_name}}" \
  --asset-or-decision "{{asset_or_decision}}" \
  --url "{{funnel_url}}" \
  --offer-or-plan "{{offer_or_plan}}" \
  --target-audience "{{target_audience}}" \
  --conversion-goal "{{conversion_goal}}" \
  --traffic-source "{{traffic_source}}" \
  --competitors "{{competitors_or_alternatives}}" \
  --payment-link "{{payment_link}}"
```

Do not generate a proposal before scope is clear.
