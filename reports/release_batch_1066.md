# Batch 1066: page 156 research and release audit

Research dates: November 28–29, 2026 (America/New_York).

## Reviewed evidence

- All 46 printed rows have separate active profiles and saved dispositions:
  18 identity reviews, one temporal review, ten occupation-only results,
  14 archival reviews and three verified employers. Herman Friis's
  [opening checkpoint](research_batch_1066_opening.md) is separate.
- Stewart French's civilian roles include 1930s reporting, federal legal
  work in New York, and service to the governor of the U.S. Virgin Islands.
  The island role is his last documented civilian employment before Army
  service. His Army-to-OSS transfer is a separate claim; no judicial
  district, precise Army unit or transfer date is inferred.
- The 1940–1941 Port Huron directory names F. N. Meacham Co. as Arthur
  Frizzell's employer. The matching full name and locality in the obituary
  and the official OSS history corroborate the profile. The directory does
  not establish an exact role or whether the job lasted until his 1943
  Army enlistment. Infantry service preceding OSS is separate.
- Two contemporary documents confirm Hubert Freyn's Yenching exchange
  attendance. The later notice identifies his former China Journal editorship
  but does not date it precisely; it remains a qualified claim. The archival
  label for his 1942 China News Service correspondence is an affiliation,
  not proof of payroll or a dated transfer.
- The finding aid and oral-history description identify Paul Frillman's
  early American Volunteer Group chaplaincy. The periodical's photograph
  or the memo's restricted text is not republished. His mission assignment
  at Hankou is a qualified professional affiliation, without an earnings
  assertion. The sources did not distinguish all later military postings.
- The Texas Aggie identifies Paul Froberg as a junior when he volunteered
  in 1943. A contemporary local newspaper and the OSS Detachment 101
  memorial corroborate the identity. The school is not an employer.
- The Army scan covered 9,200,232 records: 15 eligible rows, 13 hits,
  two nonhits, ten exact or compatible names, and three flagged name
  differences. Twelve accepted observations (ten occupational categories
  and two student categories) are qualified, not named employers. Two
  spelling variants have independent evidence; the Louis Freund hit
  remains plausible only. The two separately printed Walter L. Freund
  entries form a review group, not a merge, and the private-grade row
  does not inherit the corporal's occupation.
- Exact-name, variant, wartime and employment discovery was reviewed
  with NARA, CIA, library or other source checks. Missing evidence is not
  evidence of unemployment. No authenticated Catalog API request was used.

## Reproduction and coverage

Generate the dossier with `python3 -m scripts.generate_batch1066_page156_bundle`.
SHA-256: `e3f6680945848cf2b370badd9a9e7ee9c35bc9084b15cbb064c43f1aca8545fc`.
The bundle applies 27 source registrations, 13 organization registrations,
26 affiliations, 26 claims, 101 claim-source links, 45 updates, and 45
documented attempts. The separate Army review CSV applies 12 acceptances
and one plausible-but-withheld result without raw identifiers. Disposable
replays and canonical imports passed integrity and foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Index rows linked | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,173 of 23,935 | 75.9265% |
| People with a verified affiliation | 1,278 of 23,935 | 5.3395% |
| People with a verified employer | 587 of 23,935 | 2.4525% |
| People assessed for archival review | 17,050 of 23,935 | 71.2346% |

The archival assessment metric does not represent files physically examined.
There are 5,762 not started, 1,262 in progress, 10,599 requiring archival
review, 33,549 saved attempt records and 8,503 citations across 4,801
distinct documents. Confidence counts across claims: 2,053 confirmed,
5,759 high, 3,464 medium, 276 low, 480 conflicting and two unresolved.
There are 128 pages with unstarted people. The project is not complete.
The [immutable release coverage report](https://github.com/therealjameswilson/before-oss/blob/4196d8e2d71c30832b419460f0ead58b4a2982dd/reports/research_coverage.json)
preserves these figures independently of later local research.

## Local verification

- All 180 Python tests and all seven gates of the 200-profile automated
  audit passed. The audit does not infer gender from indexed names.
- The public projection contains 23,935 profiles, 1,457 organizations,
  5,051 affiliations, 7,190 sources and 11,752 published, qualified or
  conflict claims. All 67 local assets (146,958,945 bytes) matched the
  manifest, SHA-256 `b54afad66bccd943157617707ceebfccbb6958426452c1fa20428b6455d05d00`.
- All 81 bounded browser checks passed on desktop, phone and tablet,
  including 30 accessibility checks. The project-path build produced
  25,448 pages, and every internal link resolved. The link check inventoried
  52,704 external URLs; it did not test each one.
- The privacy audit checked 25,520 artifacts against 12,926 normalized
  service identifiers and 120 formatting variants, with zero unexpected
  matches.

## Publication

- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46227732990)
  succeeded from commit `4196d8e2d71c30832b419460f0ead58b4a2982dd`.
  Independent live verification matched all 67 assets, eight core routes
  including the oil-company directory, 48 source-register pages and all
  46 updated profiles.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46227732991)
  passed. GitHub forced older workflow actions onto Node.js 24; this
  warning did not affect publication.
- The [Batch 1067 opening checkpoint](research_batch_1067_opening.md)
  preserves two subsequent page-157 reviews outside the public snapshot.
