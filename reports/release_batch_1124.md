# Batch 1124 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at commit `edca3685d090bcb7fbd33642dc2272030150f3ab`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46362143930)
  completed successfully. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46362143918)
  tracks that commit.
- Independent verification matched **67** canonical assets
  (**159,316,902** bytes), **8** core routes, **56** source-register
  pages and **46** updated profiles. The snapshot comparison found
  no changed profiles outside page 214.
- **585** Python tests, **81** browser checks including **30**
  accessibility checks, and the **200-profile** audit passed.
  Two production builds matched byte for byte. See [link and
  redaction checks](link_check.md).

The [closing report](research_batch_1124_page214_closing.md) gives
published coverage. The page 215 checkpoint is not in this release.
