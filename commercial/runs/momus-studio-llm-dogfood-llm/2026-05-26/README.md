# Run Folder Template

Copy this folder for each client run:

```text
commercial/runs/<client_slug>/<yyyy-mm-dd>/
```

## Folder Contract

- `intake.yaml` — client inputs
- `assets.md` — URLs, screenshots, competitor notes, ad copy
- `traces/` — raw synthetic buyer outputs
- `coded_findings.csv` — coded observations
- `report.md` — client-facing report
- `summary.md` — short delivery-call summary
- `permissions.md` — testimonial, anonymization, and case-study permissions

Raw traces should be preserved. If analysis changes, create a new coded file or report revision rather than editing trace content.
