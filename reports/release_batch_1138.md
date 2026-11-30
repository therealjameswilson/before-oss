# Batch 1138 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/)
  deployed at `a04bec0415f936e6a59c5fdb45910fab31dbf7aa`.
  Both [GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46401538244)
  and the [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46401538301)
  completed successfully for this commit.
- Independent verification matched **67** canonical public assets
  (**161,706,778** bytes), **8** core routes, **58** source-register
  pages and all **44** updated profiles. A first check encountered
  a temporary HTTP 503; a later full check passed. The
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  returned HTTP 200 with **16** people across **16** companies.
- **591** Python tests, **84** browser checks (including **30**
  accessibility checks) and the **200-profile** audit passed locally.
  The two builds matched byte for byte. See the
  [link and redaction checks](link_check.md).

See the [published coverage](research_batch_1138_page228_closing.md)
and [next working checkpoint](research_batch_1139_page229_opening.md).
