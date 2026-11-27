# Pipeline Skeleton

This directory is reserved for small automation scripts that make the commercial workflow repeatable.

Create a run shell:

```text
new_run <client_slug>
```

Expected behavior:

- Create `commercial/runs/<client_slug>/<yyyy-mm-dd>/`
- Copy files from `commercial/runs/_template/`
- Copy `commercial/workflows/client_intake.yaml` to `intake.yaml`
- Create empty `traces/`
- Print the next manual steps

Keep scripts boring and local until the first paid workflow has been delivered.

## Smoke-Test Script

`run_sample_study.py` creates a deterministic dogfood run against the Momus Studio website:

```sh
python3 commercial/pipeline/run_sample_study.py
```

It writes traces, coded findings, a report, and a summary under:

```text
commercial/runs/momus-studio-dogfood/<yyyy-mm-dd>/
```

Use this to verify the workflow before spending API calls.

## Next Stack Scripts

Capture a page into a run:

```sh
python3 commercial/pipeline/capture_page.py https://momus.studio/ \
  --out-dir commercial/runs/<client>/<date>/captures \
  --label homepage
```

Run a local structured study:

```sh
python3 commercial/pipeline/run_study.py \
  --client "Momus Studio" \
  --url https://momus.studio/ \
  --date 2026-05-26 \
  --overwrite
```

Run an LLM-backed cohort study:

```sh
python3 commercial/pipeline/run_llm_study.py \
  --client "Momus Studio LLM Dogfood" \
  --url https://momus.studio/ \
  --offer "Synthetic Buyer Lab beta audit" \
  --target-buyer "agency owners, paid media marketers, and operators with active funnels" \
  --conversion-goal "beta audit application" \
  --competitor "generic ChatGPT page review" \
  --competitor "traditional CRO audit" \
  --competitor "user testing" \
  --sessions-per-cohort 1 \
  --date 2026-05-26 \
  --overwrite
```

Run a context-only LLM-backed pre-mortem when there is no live URL yet:

```sh
python3 commercial/pipeline/run_llm_study.py \
  --client "Example Product Idea" \
  --context-file commercial/templates/context_brief.md \
  --offer "New offer or campaign plan" \
  --target-buyer "target audience description" \
  --conversion-goal "desired action or decision" \
  --competitor "status quo alternative" \
  --competitor "direct competitor" \
  --competitor "do nothing" \
  --sessions-per-cohort 5 \
  --client-slug example-product-idea
```

The runner loads `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` from `../.env`, saves raw JSON plus Markdown traces, writes `coded_findings.csv`, and assembles `report.md`.

Run a campaign pre-mortem:

```sh
python3 commercial/pipeline/premortem.py \
  --campaign "Synthetic Buyer Lab Meta beta" \
  --url https://momus.studio/ \
  --channel "Meta ads" \
  --audience "agency owners and paid media marketers"
```
