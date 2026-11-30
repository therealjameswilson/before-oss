# Batch 1135 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) is
  live at `836295c0ae2e72a3f476cdbefc37881209eace4e`.
  [GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46391679745)
  and the [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46391679721)
  finished successfully for that commit.
- Independent verification matched **67** public assets
  (**161,272,562** bytes), **8** core routes, **58** source-register
  pages and all **46** changed public profiles. One transient HTTP 503
  cleared on retry. The [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  returned HTTP 200 and lists **16** people across **16** companies.
- **591** Python tests, **81** browser checks (including **30**
  accessibility checks), and the **200-profile** audit passed locally.
  Two production builds matched byte for byte. Links and privacy checks
  are recorded in the [quality report](link_check.md).

See [published research coverage](research_batch_1135_page225_closing.md)
and [the next working checkpoint](research_batch_1136_page226_opening.md).
