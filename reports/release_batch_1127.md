# Batch 1127 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and
  the [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `66d6ba692f6fde6916a805ef323cda2ee9ad064e`.
- The [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46370305954)
  succeeded. The [separate test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46370305959)
  tracks the same commit.
- Independent checks matched **67** public assets (**159,937,829**
  bytes), **8** core routes, **57** source-register pages and **45**
  directly loaded profiles. All revised profiles are linked to p. 217.
  The retired Hoshide route was separately checked against its live
  canonical redirect.
- **585** Python tests, **81** browser checks (including **30**
  accessibility checks), and a **200-profile** audit passed. Two
  production builds matched byte for byte. See [link and redaction checks](link_check.md).

See [published coverage](research_batch_1127_page217_closing.md) and
the [next local checkpoint](research_batch_1128_page218_opening.md).
