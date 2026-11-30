# Batch 1116 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `4fd96b84177c35a8054b7f213e5b3e02394f0cc1`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46340772611): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46340772502): succeeded.
- Independent hosted verification matched **67** assets and
  **157,790,414** bytes at manifest SHA-256
  `cabf5cdb1d4dce5cd6450d0c4dae002efb88d01dec239c514c8bd32358ceb828`.
  It also verified **8** core routes, **55** source-register pages, and
  all **46** changed profiles.
- Local QA: **543** Python tests, **81** browser checks including
  **30** accessibility checks, the **200**-profile audit, and SQLite
  integrity and foreign-key checks passed. All links within **25,596**
  HTML files resolve. The public identifier audit found zero
  unexpected full matches. Two complete production builds have identical
  [tree hashes](link_check.md).

Published counts are in the [page 206 closing report](research_batch_1116_page206_closing.md).
The next checkpoint (page 207, Hideo Hoshide) is not part of the public
release.
