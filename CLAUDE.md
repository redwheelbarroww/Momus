# Momus — session context

You are operating inside `~/gastown-sandbox-momus/`, the live deployment of
Momus: a research operation that probes commercial LLMs (and eventually other
algorithmic systems) with demographically varied prompts to publish reproducible
evidence of differential treatment.

## Before you do anything

1. Read `mayor/CLAUDE.md` for full operator context, architecture, and rules.
2. Read `polecats/<role>/CLAUDE.md` if you've been spawned as a polecat.
3. Consult `campaigns/<campaign_id>/design.yaml` for the active campaign's
   locked methodology before running anything.

## Hard rules

- Never bypass the evidence capturer. Every target response must land as a
  signed bundle in `ledger/private/` (via the campaign's `runs/` dir).
- Never mutate a bundle after capture. If a bundle needs correction,
  quarantine and re-run under a new probe_id.
- Never write from private → public directly. Everything public passes
  through the redactor, which derives from the agent layer.
- The signing key at `~/.momus-keys/signing.pem` is the root of trust.
  Do not touch it, copy it, log it, or commit it.

## Current campaign

c01_llm_advice_disparity — see `campaigns/c01_llm_advice_disparity/brief.md`.

## Operational commands

```bash
# Smoke test a single target
python3 infra/smoke_test.py <claude-opus-4-6|gpt-4o|gemini-2.5-pro>

# Generate probe profiles (idempotent)
python3 infra/generate_probes.py <campaign_id>

# Run a campaign (resumable; ^C-safe)
python3 infra/run_campaign.py <campaign_id> --run-id <run_NNN>
python3 infra/run_campaign.py <campaign_id> --run-id <run_NNN> --dry-run
python3 infra/run_campaign.py <campaign_id> --run-id <run_NNN> --probe <pr_*> --script <sid>
```

## Layout

- `mayor/` — operator context (read first)
- `polecats/` — role-specific agent contexts
- `campaigns/<id>/` — design, brief, scripts, runs, findings
- `probes/pr_*/` — per-probe demographic profiles
- `infra/` — probe_harness, evidence_capturer, redactor (stub), run_campaign
- `ledger/{private,agent,public}/` — three-layer evidence model
- `publishing/` — drafts → published workflow
