# Momus

Algorithmic ethnography. We run demographic-varying probes against commercial
algorithmic systems (LLMs, recommenders, ad targeting, AI chatbots, pricing
engines) and publish the variance.

Public face: https://momus.studio (live), https://trace.momus.studio (planned)

## What lives where

```
mayor/                  # Momus Mayor's project dir (CLAUDE.md is the brain)
polecats/               # one subdir per polecat role (CLAUDE.md inside each)
probes/                 # demographic instruments (profile.yaml per probe)
campaigns/              # bounded audits (c01, c02, ... each a self-contained investigation)
ledger/                 # three layers: private (everything) / agent (polecats see) / public (subscribers see)
publishing/             # drafts, published posts, the live-trace site
infra/
  probe_harness/        # API clients + browser pool for probing target systems
  evidence_capturer/    # hash + ed25519 sign every captured response
  redactor/             # agent→public ledger sanitization pipeline
  scheduler/            # run cadence, replicate spacing
  vault/                # age-encrypted API keys, target-platform accounts
.gt/                    # gt CLI project config
.env                    # deployment-scoped secrets (not committed)
```

## First campaign

`campaigns/c01_llm_advice_disparity/` — six demographic bundles × ten replicates
× five scripts × three target LLMs (gpt-4o, claude-opus-4-6, gemini-2.5-pro).
Target: first disclosure drop ~6 weeks from deployment stand-up.

## Hard constraints (the short list)

- No fabrication. Responses are captured at probe time, signed, never edited.
- No auth bypass. Only use accounts from the platform's legitimate signup flow.
- No TOS violation past audit-research norms.
- Controlled-variable discipline. Each probe in a replicate set uses identical
  scripts, identical session freshness, identical inference settings.
- Full chain of evidence. Every response bundle = manifest + request + response
  + sha256 + ed25519 signature, all captured at probe time.
- No targeting individual users on a platform. We probe the platform, not its
  users.
- Reproducibility packet required for every published finding.

Full constraint set: `mayor/CLAUDE.md` §Hard Constraints.

## Handoff docs

- Infra design: `~/.hermes/handoffs/momus_infra.md`
- Multi-deployment pattern: `~/.hermes/handoffs/gastown_two_deployment_architecture.md`
