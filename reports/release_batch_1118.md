# Batch 1118 release verification

- [Public site](https://therealjameswilson.github.io/before-oss/)
  and [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live. The release commit is `e9ca68fbbac2171820833d03a48630a3da669332`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46346309891)
  succeeded. The [GitHub test run](https://github.com/therealjameswilson/before-oss/actions/runs/46346309947)
  later completed successfully.
- Hosted verification matched all **67** manifest assets
  (**158,317,673** bytes), **8** core routes, **56** source-register
  pages, and all **45** changed profiles. Roger Hilsman's previously
  reviewed profile and all profiles on other index pages remained unchanged.
- Local checks passed: **555** Python tests, **78** browser checks
  including **30** accessibility checks, the **200**-profile audit,
  SQLite integrity and foreign keys, and export redaction. Two complete
  [production builds](link_check.md) matched byte-for-byte.

The [page 208 closing review](research_batch_1118_page208_closing.md)
contains the published snapshot's coverage and evidence. New page
209 findings are saved separately until the next release.
