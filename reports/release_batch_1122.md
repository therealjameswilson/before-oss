# Batch 1122 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live. Release commit: `b5e20d516bddac1e113abbbeebeda304552b5ebf`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46357722517)
  completed successfully. The separate [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46357722403)
  also succeeded on the release commit.
- The independent verifier matched **67** canonical assets
  (**159,123,575** bytes), **8** core routes, **56** source-register
  pages, and **42** changed profiles. No profiles outside page 212
  changed in the SQLite-to-public comparison.
- **580** Python tests, the **200-profile data audit**, and **81**
  release browser checks passed, including **30** accessibility
  checks. Two builds matched byte for byte. The [link and redaction
  checks](link_check.md) record the external-link access exception.

The [closing report](research_batch_1122_page212_closing.md)
gives the exact published coverage and replay steps.
