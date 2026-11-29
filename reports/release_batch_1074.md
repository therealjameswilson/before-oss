# Batch 1074: page 164 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries on
page 164 have individual saved outcomes: 23 identity reviews, 11 archival
reviews, ten occupation-only results, one earlier employer result, and
one conflicting-source disposition. The release adds 46 first attempts:
43 in the main bundle and three in the [opening checkpoint](research_batch_1074_opening.md).

- The two Peter G. Gavreledes rows remain distinct. Only the one with an
  independently matched protected field links to the Army casualty record.
  The [War Department casualty list index](https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/world-war-ii-honor-list-dead-and-missing-state-new-york-adjutant-generals-office-washington-war-department-1946/G)
  and [cemetery transcription](https://www.interment.net/data/italy/toscana/florence-american-cemetery/records-e-g.htm)
  establish identity, not a pre-OSS transfer or employer.
- The original image spells **Gearheart**. Ernest T. Gearheart Jr. appears
  as counsel in a [1941 Virginia opinion](https://syfert.com/virginia/cases/177-va-36/wallace-v-brumback).
  [His obituary](https://www.washingtonpost.com/archive/local/2000/07/25/obituaries/a8619b54-87ac-4585-a3b6-17db77331c1a/)
  dates the start of his practice to 1938. A later partnership is not
  projected backward as his earlier employer.
- A [scholarly obituary](https://doi.org/10.1017/S0021911800016703) documents
  William Gedney's Whitman College degree and prewar secondary English
  teaching. The civilian occupation is corroborated by the Army linkage;
  the employing schools are not named. A [wartime roster reproduced by
  the Linguistic Society of America historian](https://languagelog.ldc.upenn.edu/myl/JoosImprovisingReconverting.pdf)
  identifies his military language unit but does not date its relation
  to his OSS affiliation.
- George Gebetsberger's [obituary](https://www.fitzgeraldfuneralservice.com/obituaries/george-gebetsberger)
  and Army category support a qualified school affiliation. The Sun Oil
  work in the obituary is postwar and is not counted as pre-OSS employment.
- The two Eldred Gegenheimer rows retain their differing initials. The
  published 1960 patent is not evidence of pre-OSS employment. Ignace J.
  Gelb's university namesake remains a lead. The 18 Army decisions include
  16 acceptances, one damaged name retained as plausible and one outright
  name conflict. Code 993, the unresolved 098 definition, and the late
  Army entries do not support earlier employers or organizations.

## Reproduction and coverage

`python3 -m scripts.generate_batch1074_page164_bundle` recreates 43 first
attempts and updates, 16 affiliations, 19 claims, 70 claim-source links,
13 source registrations, three organization registrations (one reused)
and 18 candidate decisions. Bundle SHA-256:
`b93a25d649247bf3a623cec1eebb776dce7e392c07deff23631885a3da1f2629`.
The disposable replay and canonical import passed the source-row and
SQLite checks. Exact-name discovery and targeted source review were used;
no authenticated NARA Catalog API access or physical file review occurred.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked printed rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,536 of 23,935 | 77.4431% |
| People with a verified affiliation | 1,300 of 23,935 | 5.4314% |
| People with a verified employer finding | 578 of 23,935 | 2.4149% |
| People assessed for archival follow-up | 17,396 of 23,935 | 72.6802% |

There are 5,399 not started, 1,262 in progress, 10,683 requiring archival
review and 33,912 saved attempts. There are 8,648 source registrations
across 4,911 distinct documents and 713 potential duplicate groups.
Claim confidence: 2,058 confirmed, 5,802 high, 3,545 medium, 288 low,
482 conflicting and two unresolved. The employer metric includes
documented self-employment and excludes unnamed employers. Archival
assessment is not a physical personnel-file review.

## Validation and publication

- All 221 Python tests and the seven automated checks in the 200-profile
  audit passed. The audit does not infer gender from names.
- The public projection contains 23,935 profiles, 1,479 organizations,
  5,170 affiliations, 11,883 claims and 7,322 public source registrations.
  Two builds from matching reviewed databases produced the same 67-asset
  manifest (148,706,799 bytes), SHA-256
  `a45185ec64c508126754206d5eaf2876ce3a8f0af96a80e10f55caa2e0b67448`.
- The project-base-path build generated 25,471 HTML pages and matched
  all 23,935 profiles to the 26 directory shards. The privacy scan
  examined 25,543 artifacts against 12,926 protected identifiers and
  120 formatting variants and found zero unexpected matches.
- The 81 bounded browser tests passed, including 12 release checks and
  30 accessibility checks at desktop, tablet and phone sizes. All internal
  links resolved. The scan inventoried 52,803 distinct external URLs;
  it did not check every external page live.

- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46238812724)
  succeeded from commit `8ee5a8d706317bb63f02df301227965ec1fb8998`.
  Independent verification matched 67 public assets, eight core routes,
  49 source-register pages and all 46 changed profiles. A transient
  HTTP 503 during the first check cleared on the second.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46238812737)
  passed, including the historical tests and the public identifier scan.
  The [live oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  was verified separately and excludes the postwar Sun Oil job.
- [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/8ee5a8d706317bb63f02df301227965ec1fb8998/reports/research_coverage.md)
  is pinned to the release. The [Batch 1075 opening checkpoint](research_batch_1075_opening.md)
  records the three later outcomes in the working database.
