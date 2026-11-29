# Batch 1068: page 158 research and release audit

Research date: November 29, 2026 (America/New_York).

- All **46 printed rows** on page 158 remain separate and have saved
  outcomes: 27 identity reviews, eight archival reviews, eight occupation-only
  results, one identity conflict, one earlier verified employer, and one
  verified immediate employer from the [Shuji Fujii opening checkpoint](research_batch_1068_opening.md).
- The [1929 federal report](https://www.govinfo.gov/content/pkg/SERIALSET-09023_00_00-002-0616-0000/pdf/SERIALSET-09023_00_00-002-0616-0000.pdf)
  and [institutional history](https://harryfultz.edu.al/historiku/) support
  Harry T. Fultz's 1922–1933 directorship at the Albanian Vocational School.
  The American Red Cross connection is separate; the report does not establish
  his payroll arrangement. The University of Chicago teaching report is
  qualified. His [1945 State Department appointment](https://history.state.gov/historicaldocuments/frus1945v04/d1)
  followed OSS, and is not shown as an earlier employer.
- The Army scan covered 9,200,232 records and compared 16 eligible rows:
  15 candidates at 14 distinct matches and one nonhit. Nine accepted
  comparisons support bounded categories, including Robert A. Funk's
  student status. Five variants remain plausible and the Furr middle-initial
  mismatch is conflicting. The Funari and Furnari rows share a protected
  identifier; they were not merged and no occupation was assigned.
- C. A. Fuqua's 1941 Army field, code 855, documents petroleum-refining
  work without a company. A [May 1940 court opinion](https://law.justia.com/cases/federal/district-courts/FSupp/33/90/1735511/)
  names an Artie Fuqua at Howard County Refining Co.; a
  [1983 obituary](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/0aeac584-4daf-45b5-bf1a-fced511348ce/content)
  mentions Sun Oil but does not date the start. Neither establishes the
  named pre-OSS employer, and neither was projected into his public profile.
- The [Smithsonian certificate](https://americanhistory.si.edu/collections/object/nmah_1322806)
  anchors Donald J. Fugitt's wartime identity, not an earlier job. Earl
  Fuller's Bilbao lead is qualified; the two studies have the same author.
  Masuji Fuji and Shuji Fujii remain separate. Neither related spelling nor
  proximity in the index justifies transferring an employer.
- Every row had exact-name OSS and employment discovery and a separate
  restricted-domain sweep of official and archival collections. The
  targeted leads above were individually examined. Missing online evidence
  does not establish that a person was unemployed. No authenticated
  Catalog API requests were made.

## Reproduction and coverage

`python3 -m scripts.generate_batch1068_page158_bundle` recreates 45
first documentary attempts, 45 updates, 12 affiliations, 19 claim records
(five withheld), 19 source registrations, 66 claim-source links, and three
organization registrations (two reused). SHA-256:
`d921f2188c0fe18f865c7f6498d7d4ad47003769fe1aef16d516835b4774af1c`.
The import was replayed twice without duplicating the attempts, then applied to
canonical SQLite. The separate Army decision CSV applies 15 decisions.
Integrity and foreign-key checks passed.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,265 of 23,935 | 76.3108% |
| People with a verified affiliation | 1,283 of 23,935 | 5.3604% |
| People with a verified employer | 590 of 23,935 | 2.4650% |
| People assessed for archival review | 17,138 of 23,935 | 71.6023% |

There are 5,670 not started, 1,262 in progress, 10,620 requiring archival
review, 33,641 saved attempt records, and 8,551 citation registrations for
4,841 source documents. The research database has 2,054 confirmed, 5,770
high, 3,488 medium, 285 low, 480 conflicting and two unresolved claim
records. Archival assessment does not mean a file was physically examined.

## Build and validation

- All 190 Python tests and seven gates of the 200-profile automated sample
  passed. The sample does not infer gender from names.
- The GitHub Pages build produced 25,453 static HTML files and the
  compressed snapshot check matched all 23,935 profiles against 26 shards.
  Astro and TypeScript had zero errors, warnings or hints.
- All 84 bounded browser checks passed, including 15 checks for this batch
  and 30 accessibility checks at desktop, phone and tablet sizes. All
  internal links resolved; 52,733 external URLs were inventoried, not
  exhaustively checked live.
- The published projection is 23,935 profile records, 1,461 organizations,
  5,083 affiliations, 7,226 source records, and 11,788 claims. The local
  release manifest matched all 67 assets (147,379,147 bytes), SHA-256
  `fbab6260370350a3d60029c80ec552d8633b54a18388d5304cc4929189916254`.
- The privacy check found zero unexpected matches in 25,525 artifacts
  against 12,926 normalized protected identifiers and 120 format variants.

## Publication

- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46230807498)
  succeeded from commit `e999ff8fd2f2f13df842e7abf345b62189107e07`.
  Independent live verification matched 67 assets, eight core routes,
  49 source register pages and all 46 updated profiles. The live
  [oil-company directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  displays 15 people across 16 companies.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46230807465)
  passed, including the production build, browser and accessibility
  checks, historical-batch tests and the public identifier audit.
- [Exact deployed coverage statuses](https://github.com/therealjameswilson/before-oss/blob/e999ff8fd2f2f13df842e7abf345b62189107e07/reports/research_coverage.md)
  are pinned to the release commit. The working SQLite totals advance
  separately in the [Batch 1069 checkpoint](research_batch_1069_opening.md).
