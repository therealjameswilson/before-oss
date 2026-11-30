# Batch 1136 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) is
  live at `430402789c58ae412aeb229062d0ab4e5fc9706e`.
  The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46395677903)
  completed successfully for that commit. The
  [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46395677893)
  also finished successfully for the same commit.
- Independent verification matched **67** public assets
  (**161,444,302** bytes), **8** core routes, **58** source-register
  pages and all **44** changed public profiles. Direct live checks also
  confirmed the Iwatsubo and Iverson evidence and the
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/),
  which returned HTTP 200 with **16** people across **16** companies.
- **591** Python tests, **84** browser checks (including **30**
  accessibility checks), and the **200-profile** audit passed locally.
  Two production builds matched byte for byte. Links and privacy
  checks are recorded in the [quality report](link_check.md).

See the [published coverage](research_batch_1136_page226_closing.md)
and [the next working checkpoint](research_batch_1137_page227_opening.md).
