# Batch 1112 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `913f75a71c4c98a5b5708c0688494fdd32d80f97`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46327474671): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46327474707): succeeded.
- Independent hosted audit verified **67** manifest assets and
  **156,762,325** bytes, manifest SHA-256
  `5b5283217afd90444b7d47297c4cc023fd6479309e51eb8b2ce424146f319969`,
  **8** core routes, **55** source-register pages, and **43** updated profiles.
- Local QA: **505** Python tests, **81** browser checks including **30**
  axe checks, **200**-profile audit, **25,585** HTML files with resolving
  internal links, deterministic production build, and zero unexpected
  full protected identifiers.

See the [page 202 closing report](research_batch_1112_page202_closing.md)
for the evidence findings, exact published counts and remaining work.
