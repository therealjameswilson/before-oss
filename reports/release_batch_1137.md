# Batch 1137 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) is
  live at `bb1fdb9cd0c7831489d08c8d5f7f545ad7c8b811`.
  The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46398530377)
  completed successfully for this commit. The
  [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46398530463)
  also completed successfully for this commit.
- Independent verification matched **67** canonical public assets
  (**161,530,543** bytes), **8** core routes, **58** source-register
  pages, and all **46** updated profiles. The check also confirmed
  Jacot's qualified occupation and the
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/),
  which returned HTTP 200 with **16** people across **16** companies.
- **591** Python tests, **81** browser checks (including **30**
  accessibility checks), and the **200-profile** audit passed locally.
  Two site builds matched byte for byte; link and privacy checks
  are recorded in the [quality report](link_check.md).

See the [published coverage](research_batch_1137_page227_closing.md)
and [the next working checkpoint](research_batch_1138_page228_opening.md).
