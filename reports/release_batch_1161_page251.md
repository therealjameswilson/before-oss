# Batch 1161: page 251 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `cc05beb7511e2479d49e79db7157963d1e1b7399`. The
[Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46514007123)
and [hosted tests](https://github.com/therealjameswilson/before-oss/actions/runs/46514007292)
both passed. Independent live verification checked **67** public data
assets (**166,366,618** bytes), **8** core routes including the
[Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/),
**61** source-register pages, and **46** direct profiles for printed page 251.
Manifest SHA-256:
`3cbe97cdb54088008ed0597bc069d9b6d631c847542585adb30ce06bf4a1e935`.

The [page 251 closeout](research_batch_1161_page251_closeout.md) adds 46
manual attempts on 45 previously searched profiles, 23 cited claims, and
one new verified named employer. George Kiss's earlier employment at
the University of Michigan is documented without asserting it was
immediately before his OSS work. The first-attempt count is unchanged.

| Measure | Published count |
| --- | ---: |
| Printed source rows preserved and linked | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| People with a saved research attempt | 22,286 (93.1183%) |
| People with a verified named employer | 694 (2.8998%) |
| People with a verified affiliation | 1,635 (6.8316%) |
| Assessed for archival follow-up | 21,066 (88.0207%) |
| Marked for archival review | 11,616 |
| Awaiting a first attempt | 1,647 |
| Citations / unique source documents | 11,186 / 6,661 |

Claim confidence counts: 2,100 confirmed, 6,589 high, 4,224 medium,
535 low, 511 conflicting, five unresolved. See the
[published coverage snapshot](https://github.com/therealjameswilson/before-oss/blob/cc05beb7511e2479d49e79db7157963d1e1b7399/reports/research_coverage.md)
for research statuses, which count profiles rather than claims.

Local verification passed **698** Python tests, a **200-profile** audit,
SQLite integrity and foreign-key checks, and **78** browser checks
including **30** accessibility checks. All **23,933** static profiles
matched the public data. Internal links passed across **25,738** HTML
files; **53,931** external URLs were inventoried, not individually
probed. The privacy scan found no unexpected complete protected
identifiers in **25,810** built files.

The first two [page 252 reviews](research_batch_1162_page252_opening.md)
are saved separately and are not part of this release.
