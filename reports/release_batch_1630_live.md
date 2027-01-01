# Batch 1630 live release verification

- [Before OSS](https://therealjameswilson.github.io/before-oss/) deployed in [GitHub Pages run 49938455516](https://github.com/therealjameswilson/before-oss/actions/runs/49938455516) on December 16, 2026, local time.
- Commit `9db30fe2748fa724acc430f53e0ff2a1544ffd28`; live manifest SHA-256 `a5cfe0e4e3b131f26bdb552d6ad6ad73f03f4aea310749c8955ce2a5887a19e5`.
- The independent live verification matched 67 assets (224,901,711 bytes), eight core routes, 103 source-register pages, 242 direct profiles, 12 legacy redirects, and all 230 source rows on PDF pages 42, 103, 108, 195, and 450.
- The live [John P. Dalberg](https://therealjameswilson.github.io/before-oss/people/1e53babf-16ab-5529-a74a-1d944e8d413f/) and [Homer A. Harrison](https://therealjameswilson.github.io/before-oss/people/b0a4f0fd-f50c-5d91-9b93-80978eb80348/) profiles show their corrected date strings. The [oil-company directory](https://therealjameswilson.github.io/before-oss/oil-companies/) still lists 21 people; no occupation-only case was added.

Run from the release checkout:

```sh
python3 scripts/verify_deployed_release.py \
  --ref 9db30fe2748fa724acc430f53e0ff2a1544ffd28 \
  --source-page 42 --source-page 103 --source-page 108 --source-page 195 --source-page 450
```
