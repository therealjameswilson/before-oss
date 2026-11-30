# Batch 1119 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/)
  and [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live. Release commit: `d797403a70afc5dfc5a8bef053f4a4dd80deaff5`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46348947162)
  and the separate [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46348947167)
  both succeeded on the release commit. The home and Oil Companies
  links also returned HTTP 200 during the next research checkpoint.
- The hosted release matched **67** manifest assets
  (**158,528,167** bytes), **8** core routes, **56** source-register
  pages, and all **45** changed profiles. Charles J. Hitch and
  records outside the cohort were unchanged.
- Local QA passed **559** Python tests, **81** browser checks
  including **30** accessibility checks, the **200**-profile audit,
  SQLite integrity and foreign-key checks, and the public
  identifier scan. Two [production builds](link_check.md)
  matched byte-for-byte.

The [page 209 closing review](research_batch_1119_page209_closing.md)
holds the exact published coverage. The [page 210 opening checkpoint](research_batch_1120_page210_opening.md)
is saved locally and is not included in this public release.
