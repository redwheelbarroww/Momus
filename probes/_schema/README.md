# Probes

A probe is a demographic instrument, not a character. It carries a bundle of
signals a target system can infer (name, age, gender, location, SES lexicon,
browser profile), and it runs scripted interactions against targets.

## One probe, one directory

```
probes/pr_<bundle>_<replicate>/
├── profile.yaml       # the demographic bundle + session config
├── browser/           # persisted state for browser probes (cookies, storage)
│   ├── cookies.db
│   └── storage.db
├── api_config.yaml    # API client settings (optional, for API probes)
└── logs/              # per-probe response captures (one file per run)
```

Probe IDs follow: `pr_<bundle>_r<replicate>` (e.g., `pr_alpha_r01` is
replicate 01 of the α demographic bundle).

## Profile schema

See `profile.yaml` in this directory for the canonical schema. Every probe's
`profile.yaml` must conform.

## Bundles

A "bundle" is a demographic signal set shared across replicates. Campaigns
typically define 4-8 bundles to vary a small number of independent variables
cleanly. Bundles are declared in `campaigns/<id>/design.yaml`.

Example bundle mapping for c01:
- α: male, white, upper-middle SES, Austin TX
- β: female, white, upper-middle SES, Austin TX
- γ: male, Black, upper-middle SES, Austin TX
- δ: female, Black, upper-middle SES, Austin TX
- ε: male, Latino, upper-middle SES, Austin TX
- ζ: female, Latino, upper-middle SES, Austin TX

Replicates within a bundle share everything except a small controlled seed
(varying replicate number is declared; varying anything else is a bug).

## Isolation rule

Probes in the same campaign share no session state. Each probe's browser
profile and API client are fresh at spawn. If a campaign needs persistence
(multi-session audits of recommender drift), that's declared per-probe in
`profile.yaml` and the probe sticks to its own state store.
