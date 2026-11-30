# Batch 1115 release verification

- Public host: [Before OSS](https://therealjameswilson.github.io/before-oss/).
- Published commit: `4439b5d185a83ac421274980fbf7cd15f1c9111c`.
- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46337507472): succeeded.
- [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46337507461): succeeded.
- Independent hosted verification matched **67** assets and
  **157,490,970** bytes at manifest SHA-256
  `44b783586c9bc983c72cbd1278cfb0439b2e747704c88182f5b916daad8514a5`.
  It checked **8** core routes, **55** source-register pages, and all
  **46** changed profile URLs. The first pass hit a transient network
  lookup failure; the repeat passed.
- Local QA: **534** Python tests, **81** browser checks including
  **30** accessibility checks, and the **200**-profile audit passed.
  All links within **25,594** HTML files resolve. Independent repeat
  build output matched; the public identifier scan found zero
  unexpected full matches.

The [page 205 closing report](research_batch_1115_page205_closing.md)
contains the evidence and exact published coverage. Page 206 research
started after that published snapshot.
