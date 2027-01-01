# Production build and data QA: Box 858

- Independent SQLite import and read-only export input matched **10**
  stable tables. Integrity and foreign-key checks passed, and a second
  import did not duplicate attempts. All **7** structural checks of
  the **200-profile** audit passed.
- Two independent public exports were byte-identical. They verified
  **67** manifest assets totaling **221,257,034** bytes. SHA-256:
  `d0c5ac7fa772f292346060b423e2410a4a5e0a5561c76dfa4c20e21f8d0cf29d`.
- The GitHub Pages-compatible `/before-oss/` build produced **26,529**
  pages with no type-check errors. The route checker matched **23,930**
  profiles in **26** shards and **11** former-profile routes. All
  internal links resolved; **65,201** external URLs were inventoried,
  not individually checked live.
- The built-site privacy scan covered **26,600** artifacts, **12,927**
  protected identifiers and **121** formatted variants. The scan and
  the independent evidence-bundle check found no unexpected matches.
- **34** focused Python tests, **9** browser tests and **4** targeted
  desktop axe checks passed. The responsive cases verify Yeiser's
  verified newspaper employer, Yempuku's separate early roles and
  Yerkes's unnamed design work and qualified military chronology.

No deployment was made. Both public routes returned HTTP 200 and
the live manifest matches the [Box 840 release](release_batch_1578_live.md).
