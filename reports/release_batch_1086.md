# Batch 1086: page 176 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows remain
separately represented, with 45 first reviews and one follow-up, including
11 first reviews in the [opening checkpoint](research_batch_1086_opening.md).
Saved outcomes are not the same as completed prehistories.

- [Jonathan S. Gould's CIA-hosted article](https://www.cia.gov/resources/csi/static/OSS-and-London-Germans.pdf#page=5)
  documents Joseph Gould's schooling at Columbia, publicist work at United
  Artists in New York, election to the Screen Publicists Guild presidency,
  and transition from Army service to the OSS. The [OSS Society account](https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=16)
  corroborates the pathway and Camp Croft training, not a permanent last
  Army unit. The Guild was an affiliation, not an employer. United Artists
  is earlier civilian employment; the sources do not prove it was Gould's
  last civilian employer.
- The [Free French and SAS memorial](https://www.parachutistesfflsas.fr/article591.html)
  and the [Paris plaque inventory](https://www.libreresistance.com/wp-content/uploads/2018/05/LA-R%C3%89SISTANCE-%C3%80-PARIS.pdf#page=155)
  document Andrée Goubillon's café during the wartime Sussex activity.
  They cannot establish when it opened or whether it preceded her assistance.
- Protected concordances support Nick P. Goschi Jr.'s student category
  (no school named) and the Charlese H. Gotschall name variation (no reliable
  work category). The different Glen V. Gould Army candidate was rejected.
  The French Gougeard dossier and Alfred Goudsmit's De Bijenkorf career remain
  unassigned without stronger links to the indexed people. The printed
  `iLeon`, `Charlese`, and different Katherine/Kathryn filings were preserved.

Page dispositions: 19 `needs_identity_review`, 14 `requires_archival_review`,
11 `occupation_only_found`, one `needs_temporal_review`, and one
`documented_prewar_employer_found`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1086_page176_bundle` recreates 35 closing
attempts, five affiliations, six claims, 20 claim-source links, seven source
registrations, four organization registrations (two reused), and three
identity-review decisions. Replays in a disposable database did not duplicate
attempts. Bundle SHA-256:
`ef4802673507f6a63d0dc7173f040ae9782149c8b22d4136872a875ada67041c`.
No authenticated Catalog API request or physical personnel-file examination
was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,074 of 23,935 | 79.6908% |
| People with a verified affiliation | 1,334 of 23,935 | 5.5734% |
| People with a verified employer or self-employment finding | 593 of 23,935 | 2.4775% |
| People assessed for archival follow-up | 17,913 of 23,935 | 74.8402% |

There are 4,861 unstarted profiles, 1,259 in progress, 10,763 marked as
requiring archival review, 34,455 logged attempts, 8,871 citation registrations
and 5,053 distinct source documents. There are 713 possible duplicate groups
and 603 profiles with conflicts. Claim counts: 2,067 confirmed, 5,866 high,
3,693 medium, 288 low, 487 conflicting and two unresolved. Archival assessment
is not physical file review.

The public projection contains 23,935 profiles, 1,508 organizations, 5,367
affiliations, 12,108 claims and 7,540 source registrations. The local verifier
checked 67 public assets (151,124,899 bytes). Manifest SHA-256:
`d4e7d8d92e7c0324b14b3ffdb88f47ef3752978691595f6acb5cc2f816129c1d`.

## Validation and publication

SQLite integrity, foreign-key checks, the stratified 200-profile audit,
282 Python tests, type checking and production build passed. All 81 browser checks passed,
including 30 accessibility checks at three viewport sizes. Internal links
resolved across 25,502 HTML pages; 52,944 external URLs were inventoried, not
all requested live. No unexpected full-identifier matches occurred across
25,574 artifacts, 12,926 normalized identifiers and 120 format variants.

[GitHub Pages deployment 46258177925](https://github.com/therealjameswilson/before-oss/actions/runs/46258177925)
succeeded from `10cf6aa5d2342d8afe3de63e605547f9d0ee584d`. Live verification
compared all 67 assets against their release hashes and checked eight core
routes, 51 source-register pages and all 46 reviewed profiles. See the
successful [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46258177900)
and the [pinned release coverage](https://github.com/therealjameswilson/before-oss/blob/10cf6aa5d2342d8afe3de63e605547f9d0ee584d/reports/research_coverage.md).
The [page 177 opening checkpoint](research_batch_1087_opening.md) is not
part of this deployment.
