# Batch 1123 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at commit `e8cee12c7d04c62020838c47071f977aed8845bb`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46359935604)
  completed successfully. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46359935566)
  tracks that release commit.
- Independent verification matched **67** manifest assets
  (**159,182,404** bytes), **8** core routes, **56** source-register
  pages, and **45** updated profiles. The public snapshot comparison
  found no other changed profiles.
- **583** Python tests, **78** release browser checks including
  **30** accessibility checks, and a **200-profile** audit all passed.
  The two builds matched byte for byte. No unexpected full protected
  identifier matches were found. See [link and redaction checks](link_check.md).

The [closing report](research_batch_1123_page213_closing.md) gives
published coverage. The page 214 opening is not yet on the public site.
