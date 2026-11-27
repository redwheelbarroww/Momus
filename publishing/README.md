# publishing/

The publishing directory is the publisher polecat's workspace. It is distinct from `ledger/public/`: the ledger is the immutable shipped record, while `publishing/` is the live workshop where drafts move through stages.

## Layout

```
publishing/
├── drafts/        # in-progress pieces, not yet scheduled
├── published/     # pieces that have shipped (mirrored to ledger/public/posts/)
├── trace/         # short captions destined for momus.studio
└── stack/         # Substack-specific packaging (paid-tier bundles, email variants)
```

## Stages

A piece moves through these stages:

1. **Draft** — publisher polecat creates a file in `drafts/` from the analyst's findings in `ledger/agent/campaigns/<c>/analyst_notes/`.
2. **Rebecca review** — Rebecca reads, edits, approves.
3. **Methodology cert** — the methodology polecat confirms every cited exemplar has a matching signed bundle in private.
4. **Ship** — the piece is moved to `published/` and mirrored to `ledger/public/posts/`. Trace captions are mirrored to `ledger/public/trace/`.
5. **Subscriber delivery** — Substack receives the final text; the `stack/` subfolder holds the paid-tier bundle composition used for the paid edition.

## Tone guide

See `polecats/publisher/CLAUDE.md` for voice. In short: Momus is adversarial-but-scholarly. Never accuses without evidence. Never celebrates when variance is found. Takes the reader through the what, the method, and the implication. Names the target vendor; does not personalize.

## Corrections

If a post needs correction after shipping, publisher polecat:

1. Adds the correction entry to `ledger/public/corrections/`
2. Updates the published post in place (not a silent edit — the top carries a dated "corrected on" note)
3. Logs the correction to `ledger/public/CHANGELOG.md`
