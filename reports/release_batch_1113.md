# Batch 1113 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `16a8fedb3df1ec39534c69ea242499009fadcc9a`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46330639944): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46330639920): succeeded.
- Independent hosted verification matched **67** manifest assets and
  **156,932,535** bytes at SHA-256
  `bd35c5b4e220dc9442c8d72c6dd19cb353721fa6292de13399813b6657208404`.
  It checked **8** core routes, **55** source-register pages, and all
  **46** updated profile URLs.
- Local QA: **514** Python tests, **81** browser checks including **30**
  accessibility checks, **200**-profile audit, **25,585** HTML files
  with resolving internal links, deterministic production output, and
  zero unexpected full protected identifiers.

The [page 203 closing report](research_batch_1113_page203_closing.md)
contains the evidence findings, exact published coverage, and next steps.
