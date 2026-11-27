"""
Analyst polecat utilities.

Modules:
    bundle_loader: read signed bundles from a run into a pandas DataFrame
    coder:         rubric-driven response coder (deterministic + LLM-assisted)
    blinding:      strip identity terms from a response before coder sees it
    stats:         cross-bundle stats runner (chi-sq, ANOVA, effect sizes)
    irr:           inter-rater reliability harness (second coder pass)
    spotcheck:     random 10% sampler for human calibration review
    findings:      variance table emitter + draft finding template

Rules the analyst polecat runs under live in polecats/analyst/CLAUDE.md.
This package provides the mechanics; the polecat provides the judgement.
"""
