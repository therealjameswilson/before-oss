# Batch 1600 public-site verification

December 13, 2026. Built from the audited, closed Box 861 checkpoint with the GitHub Pages base path `/before-oss/`.

- 45 focused Python tests passed; the suite emitted a non-failing unclosed test SQLite connection warning. The separate 200-profile structural sample passed all seven checks.
- The production build generated 26,538 pages. Astro and TypeScript checks passed; the checker reported zero errors, warnings and hints. All 23,930 static profiles match the 26 data shards; 11 former profile URLs were checked.
- All internal links resolve. The checker inventoried 65,239 unique external URLs; that is not a full external availability check.
- 15 browser tests passed on desktop, phone and tablet. The checks cover the two distinct Zamparo timelines, the retained Zbeig spelling and Navy school affiliation, Younger's two separate affiliations, the distinct Zakon filings, and the absence of unnamed petroleum and filling-station occupations from the Oil Companies category.
- All 10 desktop axe checks passed with no serious or critical WCAG A/AA violations on the tested routes.
- Verified 67 public manifest entries totaling 221,584,418 bytes. Local manifest SHA-256: `1c6fb61f2f9238bad2bbd0780cc86ad702756a5e622c391ba264dd33e17ddcd9`.
- No unexpected full private identifier appeared in the evidence bundle, 69 public export artifacts, or 26,609 production artifacts.

The live [Before OSS](https://therealjameswilson.github.io/before-oss/) and [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/) routes both returned HTTP 200. The public stats file reported 858 verified employers and 2,415 verified affiliations. The live manifest remained at `ddf307ebc5cdcd733194632c73eaa4289f5d9db5bebc38ed216b84cada125355`. No deployment was made in this batch.
