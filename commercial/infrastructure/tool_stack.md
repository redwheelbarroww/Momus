# Synthetic Buyer Lab Tool Stack

This is the practical stack for running paid Momus Studio studies.

## Current Smoke-Test Stack

Use this before the first paid client:

- Static site or page source as the asset under review
- `commercial/pipeline/new_run.py` to create a run folder
- `commercial/pipeline/run_sample_study.py` to generate a dogfood sample run
- `commercial/pipeline/run_llm_study.py` to run real LLM-backed synthetic buyer cohorts
- `commercial/pipeline/premortem.py` to stress-test a campaign before paid media goes live
- Markdown traces in `runs/<client>/<date>/traces/`
- `coded_findings.csv` for recurring friction and opportunities
- `report.md` for the client-facing deliverable

This validates folder structure, evidence discipline, coding categories, and report ergonomics.

## Production Stack

Recommended first production version:

- **Browser capture:** Playwright or Chrome headless for landing-page screenshots and text extraction
- **LLM runner:** OpenAI or Anthropic API with structured JSON outputs via `run_llm_study.py`
- **Trace storage:** immutable Markdown or JSON files per cohort/session
- **Coding:** CSV or SQLite for friction/opportunity codes
- **Report generation:** Markdown first, PDF export later
- **Delivery:** email plus a 45-minute walkthrough call

## Minimum Viable Study

For a starter audit:

1. Capture one landing page and three competitors.
2. Run five cohorts:
   - urgent buyer
   - careful comparer
   - budget-sensitive buyer
   - skeptical buyer
   - overwhelmed buyer
3. Generate 25 traces total.
4. Code friction and opportunity patterns.
5. Deliver a concise report with ranked fixes and test ideas.

## What Needs Automation Next

- JSON schema validation
- Competitor batch capture
- Quote/evidence selection from coded findings
- PDF export
- Optional SQLite layer once CSV starts to feel cramped

## Key Principle

Every trace should be saved before analysis. The client report can summarize, but raw synthetic traces should remain inspectable and labeled as synthetic.
