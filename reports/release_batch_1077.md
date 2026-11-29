# Batch 1077: page 167 and earlier occupation correction

Reviewed November 29, 2026 (America/New_York). All 46 printed page 167
entries now have individual saved outcomes: 25 need further identity
review, 14 give occupation or student status without a named employer,
five require archival review, one has qualified earlier employer
evidence, and one has a verified employer result. This batch adds
47 first reviews (all 46 page 167 profiles and one page 224 profile)
and one follow-up correction.

- The May 1944 [OSS board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  explicitly name **Montgomery Ward** for John Giannaris and separately
  record his Army-to-OSS sequence. They give Andrew Ippoliti's Army
  assignment without a civilian employer. No exact earlier Army unit
  or civilian job title is inferred. See the
  [opening checkpoint](research_batch_1077_opening.md) for item locators.
- The [1962 Bankers Trust profile](https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19620714.pdf)
  dates Max E. Gevers's hiring to 1932. A
  [1946 notice](https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19460321_section2.pdf)
  gives the Maximilian E. form. The printed Maxmilian is retained and
  the employer is qualified, not counted in verified-employer totals.
- The [1940 Ahepan](https://ahepahistory.org/AHEPA-Magazines/1940-Ahepa-Magazines-Opt.pdf)
  documents George Checas as a Danbury High School varsity player.
  The [October 1944 OSS report](https://www.elia.org.gr/userfiles/pdf_archieve/1944%2010-1244%20Ionian%20Islands%2C%20Corfu%2C%20Epirus%2C%20Sagiada%2C%20Zervas%2C%20EDES%2C%20OSS%20Missions%2C%20Sarafis%2C%20EAM-ELAS%2C%20%5B5%20pgs%5D%20226-99-52-4%20%28Admin%29.pdf)
  corroborates the indexed Ghecas name and rank. School attendance is
  not employment, and later golf work is not projected backward.
- The two Hoyt B. filings and the separate Gibbeney and Gibboney
  filings remain distinct. The Navy history is a wartime lead, not an
  individual dated pre-OSS assignment. The Wendell S. Gibbs radio job is
  established for a namesake only; there is no verified link to the OSS row.
  Donald Gibbons's broad filling-station or parking-lot code does not
  add an oil-company employer.

## Codebook correction

The [scanned Army Code No. 30 tables](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
print **0-03**, not 0-00, for architects in both the numeric table
(physical p. 170) and the alphabetic table (physical p. 175). The latter
was misread by OCR. Gust N. Giamos's code 000 is not published as a job.
An audit of the database's occupational claims and citation locators
found one earlier public architecture claim explicitly based on 000:
**Richard D. Walk** (page 488, row 1). The canonical correction records a
second research attempt, rejects the unsupported claim and affiliation
without deleting either, preserves the Army identity link, and marks the
occupation for archival review. Correctly sourced 003 claims are unchanged.

## Reproduction and coverage

`python3 -m scripts.generate_batch1077_page167_bundle` reproduces the
45 main reviews, 20 claims, 16 affiliations, 75 claim-source links,
16 source registrations, two organizations, and 18 Army decisions
(17 accepted and one plausible). Bundle SHA-256:
`3a30acd1dd559c509ba0844d31eb9017a204a7d60d91dd45cc9219297cbfc3ba`.
`python3 -m scripts.generate_batch1077_walk_correction` reproduces the
Walk correction attempt, SHA-256
`eff1d5e7cf58c47329030d955ba435356fe698304c44255dd0b346defa07e396`.
Apply `research/army_code_000_publication_decisions_batch1077.csv`
after older evidence imports to retain the withdrawal on replay.
No authenticated Catalog API or on-site personnel-file consultation was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,672 of 23,935 | 78.0113% |
| People with a verified affiliation | 1,309 of 23,935 | 5.4690% |
| People with a verified employer finding | 581 of 23,935 | 2.4274% |
| People assessed for archival follow-up | 17,522 of 23,935 | 73.2066% |

There are 5,263 not started, 1,262 in progress, 10,697 requiring archival
review and 34,050 logged attempts. There are 8,716 source registrations
across 4,953 distinct documents, 713 possible duplicate groups, and 600
conflict profiles. Claim confidence across the database: 2,061 confirmed,
5,816 high, 3,588 medium, 288 low, 487 conflicting, and two unresolved.
The rejected Walk claim remains in the database count but not the public
projection. Archival assessment does not mean physical file examination.

## Validation and publication

- The disposable replay and canonical SQLite checks passed. The automated
  stratified 200-profile audit passed seven checks; it does not infer gender
  from names in the index.
- The public projection contains 23,935 profiles, 1,485 organizations,
  5,220 affiliations, 11,947 claims and 7,385 source registrations.
  The 67-asset manifest covers 149,355,993 bytes, SHA-256
  `f0bedf932a0c3ebd5d7d8df3509b2427e9ec14837f261a5d3cdb2f917623ff11`.
- All 239 Python tests and 84 browser tests passed, including 30
  accessibility checks at desktop, tablet, and phone sizes. The build
  produced 25,478 HTML pages, with all 23,935 profiles matching the 26
  public shards. All internal links resolved; 52,841 external URLs were
  inventoried, not all checked live. The public privacy scan found no
  unexpected identifier matches across 25,550 artifacts, 12,926 protected
  values and 120 formatting variants.
- [GitHub Pages deployment 46243718188](https://github.com/therealjameswilson/before-oss/actions/runs/46243718188)
  succeeded for release commit `4dea5c4c1ab1fa72ac777c4ac4ae5473cc50074c`.
  Post-deployment verification matched all 67 manifest assets by hash,
  with eight core routes, 50 source-register pages and 48 new or updated
  direct profiles checked. The live [oil-companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  still lists 15 people and 16 historically named companies.
- The [independent GitHub Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46243718122)
  also succeeded.
- See the [Batch 1078 opening checkpoint](research_batch_1078_opening.md)
  for two subsequent reviews not yet included in the public dataset.
