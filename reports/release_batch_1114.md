# Batch 1114 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `41806f3d9012d44fa579c3ffb7f305561bd101c1`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46334212609): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46334212569): succeeded.
- Independent hosted verification matched **67** manifest assets and
  **157,170,635** bytes at SHA-256
  `d1c243ccca4eff29d2fd1501c2ca071eec9adbc6582a9de2fd5bf0392c4ffa0c`.
  It checked **8** core routes, **55** source-register pages, and all
  **43** updated profile URLs. One initial request returned HTTP 503;
  the independent repeat completed in full.
- Local QA: **524** Python tests, **81** browser checks including **30**
  accessibility checks, **200**-profile audit, **25,587** HTML files
  with resolving internal links, deterministic production output, and
  zero unexpected full protected identifiers.

The [page 204 closing report](research_batch_1114_page204_closing.md)
contains the findings and exact coverage of this published snapshot.
