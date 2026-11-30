# Batch 1134 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) is
  live at `7df457b720414201fd7a6fd5f5d70c4a94ea4d8f`.
  [GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46389420868)
  completed successfully. The [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46389420976)
  checks the same commit.
- Independent verification matched **67** public assets
  (**161,116,413** bytes), **8** core routes, **58** source-register
  pages, and all **44** changed public profiles. The
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  returned HTTP 200 and still lists **16** people across **16** companies.
- **591** Python tests, **81** browser checks including **30**
  accessibility checks, and the **200-profile** audit passed locally.
  Two production builds matched byte for byte; links and privacy
  checks are recorded in the [quality report](link_check.md).

See [published research coverage](research_batch_1134_page224_closing.md)
and [the next working checkpoint](research_batch_1135_page225_opening.md).
