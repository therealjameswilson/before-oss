# Batch 1143 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/)
  deployed at `a49096c8dfef7a913d724b5f9daf4cf57206c2d2`.
  The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46415423049)
  passed. The [separate GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46415423053)
  also passed for the same commit.
- The live verifier matched **67** canonical assets
  (**162,228,830** bytes), **8** core routes, **58** source-register
  pages and all **46** updated profiles. The live coverage figures
  match SQLite. The [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  still lists **16** people with documented work at **16** companies.
- **595** Python tests, **81** browser checks (including **30**
  accessibility checks), the **200-profile** audit and two
  byte-identical local builds passed. See the
  [link and redaction checks](link_check.md).

See the [page 233 coverage](research_batch_1143_page233_closing.md)
and the [unpublished page 234 opening checkpoint](research_batch_1144_page234_opening.md).
