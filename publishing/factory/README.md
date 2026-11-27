# Momus Research Drop Factory

The recurring unit is one **Research Drop**: a finding package that moves through evidence verification, analysis, methodology review, editorial packaging, Rebecca approval, redaction, publication, and outcome logging.

## Modes

- `working_paper` — may publish preliminary analysis only when it is explicitly labeled, its incomplete gates are disclosed, and no certified claim is made.
- `certified_finding` — may publish only after evidence integrity, IRR, human spot-checking, methodology certification, redaction, reproducibility packaging, and Rebecca approval are complete.

## Canonical inputs

1. Campaign design and locked scripts
2. Named run IDs and integrity-verified evidence bundles
3. Complete analysis outputs and coder traces
4. Methodology verdict or an explicit working-paper limitations statement
5. Release manifest naming every intended artifact and channel

## Canonical outputs

1. Canonical research page or long-form article
2. Methodology/reproducibility packet appropriate to the release mode
3. Substack package
4. LinkedIn post
5. Optional X thread and short-video script
6. Social visual
7. Publication log with URLs, date, metrics, useful replies, research contacts, and commercial signal

## Run

From the Momus repository root:

```text
python3 publishing/factory/validate_release.py publishing/factory/working_paper_001.release.json
```

The validator does not publish. It returns `READY` only when every mandatory gate and required file for the declared mode is present. Otherwise it returns `HOLD` and lists the exact release exceptions.

