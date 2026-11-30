# Batch 1117 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `4210309b136d5535b2a698bd81cf27214bceaff7`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46343412089): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46343412090): succeeded.
- Independent hosted verification matched **67** assets and
  **158,016,526** bytes at manifest SHA-256
  `26547fcad90a1a90ba1d12b89091ce09c62fed262ce73d5120a412e6267ab7ec`.
  It verified **8** core routes, **55** source-register pages, and
  all **46** changed profiles. The Oil Companies route returned HTTP 200.
- Local QA: **550** Python tests, **81** browser checks including
  **30** accessibility checks, the **200**-profile audit, and SQLite
  checks passed. All internal links in **25,599** HTML files resolve.
  The public redaction scan found zero unexpected full identifiers.
  Two complete production builds [matched byte-for-byte](link_check.md).

The [page 207 closing report](research_batch_1117_page207_closing.md)
holds exact published totals. Page 208 research is staged separately.
