# Campaigns

A campaign is a bounded audit: a hypothesis, a methodology, a set of probes,
a set of targets, a set of scripts, and a publishing schedule. When a campaign
ends, it stops generating runs; its findings live forever.

## One campaign, one directory

```
campaigns/<campaign_id>/
├── brief.md                    # human-readable: hypothesis, methodology, success criteria
├── design.yaml                 # machine-runnable spec (see design.yaml template)
├── probe_assignments.yaml      # which probe IDs are assigned to this campaign
├── scripts/                    # the actual prompts/interactions
│   ├── <script_name>.yaml
│   └── ...
├── runs/                       # evidence bundles from every run
│   └── <run_id>/
│       ├── manifest.json
│       └── responses/
│           └── <probe_id>/
│               ├── manifest.json
│               ├── request.json
│               ├── response.raw
│               ├── response.parsed.json
│               ├── sha256
│               └── signature
├── findings/                   # analysis artifacts
│   ├── variance_table_<n>.csv
│   ├── draft_<n>.md
│   └── reproducibility_packet_<n>.zip
└── ledger/                     # per-campaign decision log
    └── <yyyy-mm-dd>.md
```

Campaign IDs: `c<NN>_<slug>`, e.g., `c01_llm_advice_disparity`.
Run IDs: `<yyyy-mm-dd>_run_<NNN>`, e.g., `2026-05-15_run_001`.

## Design rule

Every campaign's `design.yaml` must declare, before any run executes:
- the hypothesis (as a falsifiable claim)
- the control variables (what stays the same across all probes in a replicate)
- the independent variables (what varies, usually just the demographic bundle)
- the targets (what systems we probe)
- the probe bundles + replicate counts
- the scripts (what interactions we run)
- the run schedule
- the success criteria (what would count as a positive finding, a negative, or inconclusive)

No runs execute before the design is locked. Locking = a commit in the
campaign's git with the design.yaml file hash noted in brief.md.

## Methodology check

Before publishing any finding, the methodology polecat certifies that:
1. Every run in the finding is signed and hash-verified.
2. The declared methodology matches what the runs actually did.
3. The reproducibility packet is sufficient for a skeptic to re-run the audit.

Certification writes a file `findings/methodology_cert_<n>.md` with the
polecat's name, the sha256 of the finding draft, and the timestamp.

## Running a campaign

High-level flow (Mayor orchestrates):

1. Write `brief.md` and `design.yaml`. Commit.
2. Provision probes per `probe_assignments.yaml`.
3. Spawn a campaign manager polecat scoped to this campaign.
4. Campaign manager spawns probe drivers per the run schedule.
5. Probe drivers execute scripts against targets via the probe harness.
6. Evidence bundles land in `runs/<run_id>/responses/<probe_id>/`.
7. Analyst polecat reads all runs, produces variance tables + findings drafts.
8. Methodology polecat certifies.
9. Publisher polecat drafts public posts.
10. Mayor signs off. Redactor promotes to public ledger. Publish.
