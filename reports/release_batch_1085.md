# Batch 1085: page 175 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows remain
separately represented and have saved first reviews, including 11 in the
[opening checkpoint](research_batch_1085_opening.md). A first review does
not complete a person's prehistory.

- [Philip Larner Gore's prepared Senate statement](https://www.govinfo.gov/content/pkg/CHRG-92shrg83360O/pdf/CHRG-92shrg83360O.pdf#page=88)
  says he joined Security Storage Company in 1935 and took military leave
  during World War II. The [Princeton memorial](https://www.princeton.edu/~paw/archive_new/PAW02-03/05-1120/memorials.html)
  corroborates the hire, OSS service and lieutenant-colonel rank. The
  company is his last documented civilian employer, not a proven
  immediate OSS predecessor. His postwar title and the precise leave
  date are not assigned. The index's Phillip spelling remains intact.
- [George Danforth Gorin's Princeton memorial](https://www.princeton.edu/~paw/archive_old/PAW99-00/04-1103/1103mem.html)
  names the insurance partnership at Davis, Gorin and Spickard, after
  his 1933 graduation. The [Army history](https://arsof-history.org/articles/v2n3_det_101_page_1.html)
  and [research citing wartime reports](https://oaktrust.library.tamu.edu/server/api/core/bitstreams/b13e7264-3688-47ef-84eb-6cd0f833fb92/content#page=98)
  corroborate his OSS identity. The insurance work is earlier employment;
  no direct transfer or last civilian role is inferred.
- The two Kermit Gordon filings stay separate. Their different protected
  fields did not match the three name candidates in the official Army
  bulk file. The economist's OPACS, OPA and Army chronology is not
  attributed to either filing. The exact-name Herbert S. Goold consular
  lead is also unassigned without an independent OSS cross-reference.

Page dispositions: 27 `needs_identity_review`, 11
`requires_archival_review`, six `occupation_only_found`, one
`verified_employer_found` and one `documented_prewar_employer_found`.
The printed spellings Eliizabeth Goodson and Thoams L. Gordon are preserved.

## Reproduction and coverage

`python3 -m scripts.generate_batch1085_page175_bundle` recreates 35
closing attempts, two affiliations, two claims, seven claim-source links,
six source registrations, and two organizations. Two replays in a
disposable copy did not duplicate the 35 attempts. Bundle SHA-256:
`4827b6c87b63fabf20f3b0b589ca062fb8b9b8810c7599e7e0549831385162d1`.
No authenticated Catalog API request or physical personnel-file
examination was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,029 of 23,935 | 79.5028% |
| People with a verified affiliation | 1,333 of 23,935 | 5.5693% |
| People with a verified employer or self-employment finding | 592 of 23,935 | 2.4734% |
| People assessed for archival follow-up | 17,869 of 23,935 | 74.6564% |

There are 4,906 unstarted profiles, 1,260 in progress, 10,749 marked
as requiring archival review, 34,409 logged attempts, 8,858 citation
registrations and 5,046 distinct source documents. There are 713 possible
duplicate groups and 603 profiles with conflicts. Claim counts:
2,067 confirmed, 5,861 high, 3,681 medium, 288 low, 487 conflicting
and two unresolved. Archival assessment is not physical file review.

The public projection contains 23,935 profiles, 1,506 organizations,
5,351 affiliations, 12,091 claims and 7,527 source registrations.
The local verifier checked 67 public assets (150,945,001 bytes).
Manifest SHA-256: `623a2a31d8e4d08c40cd177c0de14ddfd7dd59b5166726fb50f80510ec7848ba`.

## Validation and publication

The SQLite integrity and foreign-key checks, stratified 200-profile
audit and 278 Python tests passed. The production build and all 81
browser checks passed, including 30 accessibility checks at three
viewport sizes. Internal links resolved across 25,500 HTML pages;
52,939 distinct external URLs were inventoried, not all requested live.
The redaction scan found no unexpected full-identifier matches across
25,572 artifacts, 12,926 normalized values and 120 format variants.

[GitHub Pages deployment 46256675609](https://github.com/therealjameswilson/before-oss/actions/runs/46256675609)
succeeded from `f2c50b85a5a88104b07c42e46f4cdd246d070f0c`. The live
verifier compared all 67 public assets by hash and checked eight core
routes, 51 source-register pages and all 46 newly reviewed profiles.
See the successful [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46256675671)
and the [pinned release coverage](https://github.com/therealjameswilson/before-oss/blob/f2c50b85a5a88104b07c42e46f4cdd246d070f0c/reports/research_coverage.md).
The [page 176 checkpoint](research_batch_1086_opening.md) is separate.
