"""
Methodology polecat utilities.

verify_design_lock: schema + referential-integrity check on a campaign's
    design.yaml. Computes sha256 and writes it into brief.md when --lock
    is passed, so the campaign is reproducibly pinned to an exact
    methodology snapshot.

verify_run_evidence: (stub, filled in after c01 run_001 completes) per-run
    evidence integrity audit.
"""
