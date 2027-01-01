# Batch 1599 static-site and browser QA

December 13, 2026. Verified a local production build with project base `/before-oss/`.

- 45 focused Python tests passed across reviewed evidence, Army-cohort verification, public projection and privacy.
- Static build and TypeScript checks passed, with zero errors and warnings from the checker. 26,532 pages built; 23,930 profiles reconciled across 26 data shards and 11 former routes were verified.
- All internal links resolve. The scan inventoried 65,223 external URLs; it did not check their full live availability.
- Nine browser checks passed across desktop, phone and tablet: Younger career sequence, separate Zakon profiles, and the exclusion of unnamed Army work categories from Oil Companies.
- Four selected desktop axe checks passed without serious or critical violations (directory, Oil Companies, representative profile and methodology).
- Independent SQLite public exports matched byte-for-byte. All 67 manifest assets verified (221,447,570 bytes), manifest SHA-256 `fcb81c0a45f27f2b53986f6e4504ddc59caa1d45e8464a4c0d3374f0a6c506f0`.
- Unexpected full private identifier matches: 0 in the evidence bundle, 0 in public export, 0 in 26,603 production artifacts.

No deployment was made. Fresh requests to [Before OSS](https://therealjameswilson.github.io/before-oss/) and [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/) returned HTTP 200. The live manifest remains an older release, SHA-256 `ddf307ebc5cdcd733194632c73eaa4289f5d9db5bebc38ed216b84cada125355`.
