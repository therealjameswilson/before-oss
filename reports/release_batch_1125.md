# Batch 1125 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `1afd72692b4c5797e6c65b99f5cc87a1f6903acf`.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46364069034)
  completed successfully. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46364068979)
  tracks the same commit.
- An initial live check received a transient HTTP 503. A fresh check
  matched **67** canonical assets (**159,501,413** bytes), **8** core
  routes, **56** source-register pages, and **44** updated profiles.
  The snapshot comparison found no changes outside page 215.
- **585** Python tests, **81** browser checks including **30**
  accessibility checks, and a **200-profile** audit passed.
  Two builds matched byte for byte. See [link and redaction checks](link_check.md).

See [published coverage](research_batch_1125_page215_closing.md) and
the [local next checkpoint](research_batch_1126_page216_opening.md).
