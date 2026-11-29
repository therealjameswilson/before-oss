# Batch 1110 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `d525322c5ed2fbdae4df2380312fb7f30bf94ac4`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46321411217): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46321411185).
- Independent public site audit verified **67** manifest assets and
  **156,289,622** bytes against manifest SHA-256
  `274e9d0860d94d0816f6d8e2d6fdebc2febd2c75055e665691405a7b58c69fc6`,
  **8** core routes, **54** source-register pages, and **47** changed person routes.
- Local release QA: **486** Python tests, **81** browser checks (including
  **30** axe checks), **200** profile audit, exact base-path and link checks,
  zero unexpected protected-identifier matches, reproducible build hashes.

The [page 200 closing review](research_batch_1110_page200_closing.md) records
the evidence and exact published coverage. The independent check used
the immutable Git commit, not the evolving prepublication database.
