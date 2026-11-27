# GitHub Pages Deploy Notes

This site is static and ready for GitHub Pages.

## Files GitHub Pages Uses

- `index.html` — homepage
- `sample-report.html` — sample report
- `apply.html` — beta application page
- `method.html` — method note
- `privacy.html` — privacy note
- `404.html` — fallback page
- `styles.css` — shared styles
- `CNAME` — custom domain: `momus.studio`
- `.nojekyll` — disables Jekyll processing

## Recommended Deploy Path

1. Create a GitHub repo for the Momus Studio site.
2. Put the contents of `commercial/site/` at the repo root.
3. In GitHub settings, enable Pages from the default branch root.
4. Configure DNS for `momus.studio` to GitHub Pages.
5. Confirm the custom domain and HTTPS in Pages settings.

## Current Local Blocker

`gh auth status` reports the local GitHub token for `redwheelbarroww` is invalid. Re-authenticate before using `gh` to create or configure the repo.
