# Batch 1126 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `5800b93986d6872aea0e94cc958ea581f80244e2`.
- The [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46367039686)
  and [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46367039743)
  succeeded for that commit.
- Independent checks matched **67** public assets (**159,675,682**
  bytes), **8** core routes, **57** source-register pages and **46**
  directly loaded profiles. Comparison to Batch 1125 found no revised
  profiles outside page 216.
- **585** Python tests, **81** browser checks (including **30**
  accessibility checks), and a **200-profile** audit passed. Two
  builds matched byte for byte. See [link and redaction checks](link_check.md).

See [published coverage](research_batch_1126_page216_closing.md) and
the [next local checkpoint](research_batch_1127_page217_opening.md).
