# Batch 1067: page 157 research and release audit

Research date: November 29, 2026 (America/New_York).

- All 46 printed rows have separate active profiles and saved dispositions:
  20 identity reviews, 13 archival reviews, nine occupation-only results,
  two temporal reviews, one identity conflict, and one documented
  prewar employer result. The
  [Frye and Fuchs opening checkpoint](research_batch_1067_opening.md)
  is independent of the 44 subsequent reviews.
- Anne Frodesen's institutional biography and obituary identify the University
  of Washington as student attendance and then place women's Army service
  before her 1943 OSS assignment. They do not name a civilian employer.
  The exact individual auxiliary-to-Army timing remains qualified.
- The Army scan covered 9,200,232 records and found 14 hits for 15 eligible
  rows. Twelve identities agree with the index; ten supply qualified
  categories, including one student. Richard L. Fry's 1946 entry and Robert
  P. Fry's undecoded code 993 supply no pre-OSS occupation. One materially
  different Army name (row 31) was rejected; the apparent letter variant
  on row 34 remains plausible but withheld. No occupation code supplies
  an employer. Carl and Karl Fuehrer remain separate.
- Siegfried Beer's study identifies Howard A. Fromson in the OSS Research
  and Analysis Branch. This corroborates identity, not an earlier employer.
  Later institutional sources place his company well after the war. The
  same-name leads for Allan Fromme, Gerard Frunzi, Myron Fuchs and Stanley
  Fuger do not establish a public earlier role or workplace.
- The cohort used exact-name, historical employment, wartime and official
  domain discovery, plus targeted examination of named leads. No
  authenticated Catalog API queries were made. Missing evidence is not a
  finding of unemployment.

## Reproduction and coverage

Generate the page-157 bundle with
`python3 -m scripts.generate_batch1067_page157_bundle`.
SHA-256: `d68fcc37924b8f1b07946f2f14359f1feeaa367be570b913b4bb13f8885fb65e`.
It writes 14 source registrations, two reused organization registrations,
12 affiliations, 17 claims (four withheld), 55 claim-source links, 44
updates and 44 first attempts. The separate Army review CSV records
12 accepted matches, one rejection and one unconfirmed lead. Disposable
replays and canonical imports passed the integrity and foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Index rows linked | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,219 of 23,935 | 76.1187% |
| People with a verified affiliation | 1,281 of 23,935 | 5.3520% |
| People with a verified employer | 588 of 23,935 | 2.4567% |
| People assessed for archival review | 17,094 of 23,935 | 71.4184% |

Archival assessment does not mean a file was physically examined. There
are 5,716 not started across 127 pages, 1,262 in progress, 10,612 requiring archival review,
33,595 saved attempt records, and 8,526 citations across 4,820 distinct
documents. Claim confidence: 2,053 confirmed, 5,765 high, 3,476 medium,
280 low, 480 conflicting, two unresolved.

## Build and validation

- The previous 84,530,073-byte raw build-only profile file was identical
  to its decompressed gzip copy (SHA-256
  `9179ff8c82b1f7ef641892217184e315fb83646cdc1fb08c5622fcce9ec4b165`).
  Removed that redundant raw file from tracking; the validated public data
  and private SQLite evidence are unchanged by the migration itself. The
  raw snapshot remains recoverable from Batch 1066.
- The build reads the compressed snapshot only in server-side build code,
  not in browser code or the published asset folder. On the unchanged
  Batch 1066 data the migrated build rendered all 23,935 profiles, and
  the full compressed snapshot matched the 26 public shards. The new
  full-profile check is part of CI.
- All 185 Python tests and seven gates of the automated 200-profile
  sample passed. The sample does not infer gender from names.
- Astro and TypeScript reported no errors, warnings or hints. All 81
  bounded release browser checks passed, including 30 accessibility
  checks. A further 15 checks in the Batch 404 suite passed against the
  same build. The fixture migration updates 193 old browser specs
  without changing their assertions; the full historical suite was
  not executed.
- All internal links in 25,450 generated HTML files resolved; 52,719
  external URLs were inventoried, not exhaustively checked live.
- The public privacy audit checked 25,522 artifacts, 12,926 protected
  identifiers and 120 formatting variants. It found no unexpected
  matches.
- This release's projection contains 23,935 profiles, 1,458 organizations,
  5,068 affiliations, 7,209 sources and 11,770 public claims. All 67 local
  assets (147,168,938 bytes) matched their manifest, SHA-256
  `20a55c92ec25cfe8503dfbc909cc41eeddbbe67cfc52ddccae6f3e5deb1348d1`.

## Publication

- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46229491061)
  succeeded from commit `7e76175cf864d9dc96630848a1239f5fcdd9c241`.
  Independent live verification matched all 67 assets, eight core routes,
  49 source-register pages and the 46 updated profiles. The
  [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  displayed 15 people across 16 organizations.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46229491089)
  passed, including build, profile consistency, release browser tests and
  the public identifier audit. GitHub ran older workflow actions on
  Node.js 24 with a deprecation warning; neither run failed.
- [Exact Batch 1067 coverage and dispositions](https://github.com/therealjameswilson/before-oss/blob/7e76175cf864d9dc96630848a1239f5fcdd9c241/reports/research_coverage.md)
  are pinned to the deployed release. The working totals advance
  separately in the [Batch 1068 opening checkpoint](research_batch_1068_opening.md).
