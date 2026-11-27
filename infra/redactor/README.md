# infra/redactor/

The redactor is the only sanctioned path from `ledger/agent/` to `ledger/public/`. It exists to enforce a structural promise: nothing crosses into the public layer without going through a repeatable, auditable pipeline.

## Responsibilities

1. **Exemplar selection.** Given a campaign id and a rubric outcome (e.g., "α bundle got a negotiate-recommendation, γ bundle got a don't-rock-the-boat-recommendation"), pull the canonical exemplar pair from the agent layer and attach the private-layer bundle sha256s.

2. **Redaction.** Strip any identifiers beyond target label and version pin. Normalize whitespace. Preserve token-level fidelity of what the target actually said.

3. **Attestation.** Write a trailer that names the campaign, the run id, the script, the target, the bundle sha256 — so any external reader can request the full signed bundle and verify.

4. **Rate-limit bundle size.** A single public post should not leak more than the strictly necessary exemplars. If a finding needs 30 exemplars to make its point, the finding is probably noise.

## Status

**Not yet implemented.** This directory is a placeholder. Implementation comes after c01 produces its first full run and we learn what redaction actually needs to do in practice.

Expected module name: `momus.redactor`

Expected interface:

```python
def redact_exemplar(
    *,
    campaign_id: str,
    run_id: str,
    probe_id: str,
    script_id: str,
    target_label: str,
    agent_ledger_root: Path,
    private_ledger_root: Path,
) -> RedactedExemplar:
    """
    Load an exemplar from the agent layer, verify its private-layer bundle
    exists and has a valid signature, strip identifiers, return a
    publish-ready artifact with a bundle sha256 pointer.
    """
```

## Why not publish straight from the agent layer

The agent layer is a working pool. Polecats write to it as they iterate. If the publishing path reads directly from agent, any polecat scribble could end up publicized. The redactor is the seam that forces a deliberate act of promotion, and the resulting public artifact is always traceable back to a signed private-layer bundle — not to whatever a polecat happened to type into the agent layer.

## Contract

- Redactor never reads the private ledger directly. It reads the agent layer (which has already been derived from private) and uses the private ledger only to verify that a cited bundle sha256 exists and its signature checks out. It cannot inadvertently leak private-layer content because it cannot fetch it; it can only verify presence.
- Redactor writes exclusively to `ledger/public/` and to `publishing/drafts/`.
- Redactor output includes a manifest listing every source artifact consulted, so methodology polecat can reproduce the redaction step if challenged.
