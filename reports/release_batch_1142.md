# Batch 1142 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/)
  deployed at `dae8364d43c83b640f40a1b16185222de0899884`.
  The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46412644391)
  passed. The [separate GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46412644149)
  also passed for the same commit.
- The live verifier matched **67** canonical assets
  (**162,178,665** bytes), **8** core routes, **58** source-register
  pages and all **46** updated profiles. Live coverage matches SQLite.
  The [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  still lists **16** people with documented work at **16** companies.
- **595** Python tests, **81** browser checks (including **30**
  accessibility checks), the **200-profile** audit, and two
  byte-identical local builds passed. See the
  [link and redaction checks](link_check.md).

See the [published page 232 coverage](research_batch_1142_page232_closing.md)
and the [unpublished page 233 opening checkpoint](research_batch_1143_page233_opening.md).
