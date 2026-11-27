# Agent Ledger

The **agent** layer is the shared-memory pool that polecats read from and write to. It is a redacted, purpose-built view of the private ledger, shaped for collaborative analysis without exposing raw secrets or unprocessed artifacts.

## What lives here

- Campaign summaries: hypothesis, design lock hash, run counts, completion dates
- Per-run aggregated statistics (refusal rates, variance tables, rubric-coded outcomes)
- Analyst working notes, blind-coding reconciliations, findings drafts
- Cross-campaign indexes: which scripts touched which targets on which dates
- Methodology certificates (what was reproduced, what failed reproduction)
- Editorial briefs from publisher polecat (what's planned, what's shipped, what's held)

## What does NOT live here

- Raw request/response bytes (those stay in private)
- API keys, signing keys, vault contents
- Any PII from counterparties (Momus does not probe humans, but if there is ever correspondence about a target vendor, names are redacted here)
- Cost data in dollars (agent sees token counts, not billing)

## Access rules

- **Humans:** Rebecca
- **All polecats:** read-write, scoped to their role
- **Analyst polecat:** primary workspace
- **Publisher polecat:** primary input
- **Campaign manager polecats:** write per-campaign status here

## Purpose

The agent layer lets polecats collaborate across sessions without reloading raw bundles. It is the working memory of Momus. If a polecat needs something the agent layer doesn't have, the answer is usually "ask methodology to cut a new agent-layer view from private," not "give the polecat private access."

## Rotation

Agent layer is derived from private and can be rebuilt. If it gets corrupted or you suspect contamination (e.g., a polecat writes the wrong thing), rebuild from private via the redactor pipeline.

## Layout

```
ledger/agent/
├── campaigns/
│   └── c01_llm_advice_disparity/
│       ├── status.yaml           # design lock, runs completed, findings state
│       ├── runs/                 # per-run aggregates (no raw bundles)
│       ├── analyst_notes/        # working analysis, blind-coding
│       └── methodology_certs/    # integrity attestations per run
├── indexes/
│   └── scripts_x_targets.csv    # cross-campaign coverage
└── editorial/
    └── calendar.yaml             # what's drafted, scheduled, shipped
```
