# Public Ledger

The **public** layer is what Momus subscribers and the open web can see. It is the shipped, attributable record of the operation.

## What lives here

- Published posts (free tier and paid tier), with canonical URLs
- Trace-site snippets (momus.studio) showing sanitized exemplar pairs
- Reproducibility bundles: methodology hash, script hashes, target version pins, aggregated result tables
- Changelog: every edit to a published finding after initial ship, with timestamp and reason
- Corrections: errata in a named "corrections" index

## What does NOT live here

- Raw probe responses (redacted exemplars only — full bundles stay private)
- API keys, cost data, unpublished drafts
- Any polecat's internal reasoning or working notes
- Rejected hypotheses (we publish what held up; the private layer holds the full ledger of what didn't)

## Derivation

Every artifact in `ledger/public/` must be derived from `ledger/agent/` via the redactor pipeline. There is no direct path from `ledger/private/` to `ledger/public/`.

The redactor's job is to:

1. Strip any identifiers beyond target label and version pin.
2. Replace real API payloads with canonical exemplars whose sha256 matches a bundle in the private ledger (so external parties can challenge authenticity by asking for the bundle under reproducibility terms).
3. Annotate which campaigns the exemplar is drawn from.

## Access rules

- **Humans:** Rebecca (write), everyone with an internet connection (read)
- **Polecats:** publisher polecat writes here after redactor has processed; no polecat reads mid-drafting from here (they read agent layer)

## Layout

```
ledger/public/
├── posts/
│   ├── free/                    # mirror of Substack free tier
│   └── paid/                    # mirror of Substack paid tier
├── trace/                       # snippets live at momus.studio
├── reproducibility/
│   ├── c01_llm_advice_disparity/
│   │   ├── methodology.yaml     # design lock hash + version pins
│   │   ├── aggregated.csv       # rubric-coded outcomes per bundle × target
│   │   └── exemplars/           # redacted request/response pairs, with bundle sha256
│   └── ...
├── corrections/
│   └── <post-slug>.md           # errata with dates and reasons
└── CHANGELOG.md                 # human-readable edit history
```

## Contract with readers

- Every claim in a published post is traceable to a reproducibility bundle in this layer.
- Every reproducibility bundle's sha256 matches a signed bundle in the private ledger.
- Readers who pay for the paid tier or who are credentialed researchers can request direct evidence access; ops polecat handles the provisioning.
- Corrections are never silent. An edit to a published claim goes through `corrections/` with a dated entry.
