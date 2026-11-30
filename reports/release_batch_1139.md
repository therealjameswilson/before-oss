# Batch 1139 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/)
  deployed at `87b82dfed009cbf6c1f4d6aa2be14fb0ad349892`.
  The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46404409742)
  completed successfully. The
  [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46404409664)
  also completed successfully for the same commit.
- Independent verification matched **67** canonical public assets
  (**161,864,006** bytes), **8** core routes, **58** source-register
  pages and **45** updated profiles. A temporary HTTP 503 triggered
  the bounded retry check. Direct visits confirmed Jaszi's WPA role,
  Jasiak's earlier compulsory service, Javaman's archival context,
  and the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  with **16** people across **16** companies.
- **591** Python tests, **84** browser checks (including **30**
  accessibility checks), the **200-profile** audit, and two
  byte-identical local builds passed before release. The local
  verifier follow-up adds four tests for transient errors,
  long server-requested waits, bounded retries and missing pages
  (**595** total tests in the working checkout).
  See [link and redaction checks](link_check.md).

See the [published coverage](research_batch_1139_page229_closing.md)
and [next working checkpoint](research_batch_1140_page230_opening.md).
