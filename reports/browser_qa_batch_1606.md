# Batch 1606 public-site verification

December 13, 2026. Built the static site locally from the audited review-board checkpoint at GitHub Pages base path `/before-oss/`. No deployment was made.

- All 88 tests in the staged Python suite passed. A pre-existing unclosed SQLite resource warning did not affect the result. The 200-profile stratified audit passed all seven structural checks.
- Astro and TypeScript reported zero diagnostics. The build generated 26,552 pages and verified all 23,930 matching static person profiles in 26 public shards, plus 11 prior URLs.
- Every internal link resolved. The checker inventoried 65,305 distinct external links; this was not a full live external-link check.
- All 18 browser tests passed across desktop, phone and tablet. The tests distinguish teaching from direct transfer, Nicotri's historical employer from his advisory role, and disputed union/textile leads from established jobs. The previous Box 865 regressions also passed.
- Five desktop axe checks passed without serious or critical findings: homepage, directory, Oil Companies, a person profile, and methodology.
- The manifest verified 67 entries (222,342,653 bytes), SHA-256 `5169ba9690f7b46a7628c169cd9c3c58d3fa994249998bb19c05d5db7dc1e3f3`. The assembled output has 69 data assets. The evidence bundle, 69 public export assets, and 26,623 static production artifacts had zero unexpected full protected identifier matches.
- Removed only the previous batch's reproducible temporary HTML output to avoid a disk-space failure. The previous and new audited SQLite files, evidence bundles, and reports remain available.

A fresh public check found 858 verified employers and 2,415 verified affiliations on the [live stats endpoint](https://therealjameswilson.github.io/before-oss/data/stats.json), versus 875 and 2,450 in this build. The [live Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/) returned HTTP 200.
