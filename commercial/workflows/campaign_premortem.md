# Campaign Pre-Mortem Workflow

The pre-mortem is a lighter product mode inside Momus Studio. It is useful before a campaign goes live, especially when the buyer has a landing page and ad angle but not enough traffic data yet.

## Promise

Assume the campaign underperforms. Identify the most likely reasons before the budget goes live.

## Inputs

- Landing page URL or local page capture
- Campaign channel
- Target audience
- Ad hook or offer promise
- Competitor set, if available
- Budget range or launch goal

## Output

- Top failure modes
- Why each risk could hurt performance
- Pre-launch fixes
- Launch gate checklist
- Notes to revisit after first traffic data

## When To Use

- Before a Meta or Google Ads launch
- Before a landing page refresh
- Before a client strategy meeting
- Before scaling a campaign that has weak qualitative signal

## Local Command

```sh
python3 commercial/pipeline/premortem.py \
  --campaign "Synthetic Buyer Lab Meta beta" \
  --url https://momus.studio/ \
  --channel "Meta ads" \
  --audience "agency owners and paid media marketers"
```

## Productization

This can be sold as a quick add-on:

- $250 to $500 for a campaign pre-mortem
- Delivered as a short memo
- Upgrade path into full Synthetic Buyer Lab

## Boundary

A pre-mortem is not a full cohort study. It is a fast risk map and launch gate. Use the full Synthetic Buyer Lab when the client needs traces, coded findings, competitor comparison, and a more complete report.
