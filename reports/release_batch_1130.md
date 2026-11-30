# Batch 1130 release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) and the
  [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  are live at `805f0294b8f6acbd636821ca70d1e429ff613824`.
- The [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46378785861)
  succeeded. Its separate [test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46378786018)
  checks the same commit.
- Independent verification matched **67** canonical assets
  (**160,586,809** bytes), **8** core routes, **57** source-register
  pages and **47** affected profiles: all 46 records on page 220 and
  the [Hugh S. Gary profile](https://therealjameswilson.github.io/before-oss/people/35c2550c-a316-5771-a943-98eb37c21803/).
- **589** Python tests, **81** browser checks including **30**
  accessibility checks, and a [200-profile audit](profile_audit.md)
  passed locally. Two production builds matched byte for byte.
  See the [link and redaction checks](link_check.md).

See [published research coverage](research_batch_1130_page220_closing.md)
and the [next local checkpoint](research_batch_1131_page221_opening.md).
