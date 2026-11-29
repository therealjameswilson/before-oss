# Batch 1092: page 182 research and release audit

All 46 printed page 182 rows have saved first dispositions and remain
separate. Two had prior dispositions; seven first reviews are in the
[opening checkpoint](research_batch_1092_opening.md), and 37 were added
in the closing review. The closing review also updated Milton W.
Griffith's existing record; it does not count as a first attempt.

- The [OSS Personnel Board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=4)
  name Wanamaker's as Frank P. Griffo's earlier civilian employer and
  describe the Army commission and July 1943 OSS assignment separately.
  The exact name and nonshared protected field were compared privately.
  The board does not identify the store branch, final civilian employer
  or last pre-transfer Army unit. The commissioned classification is
  supported independently of the blank original grade field.
- Stanton Griffis's Hemphill, Noyes & Co. partnership is not conflated with
  his Paramount Pictures directorship. Roger Griswold's earlier trading
  and architecture employers, co-founded firm and wartime Air Corps role
  remain distinct. Their precise immediate predecessors are unresolved.
- Milton W. Griffith's 1942 Army entry records an urban rail motorman
  category, not a locomotive occupation or named transit employer. Thomas
  E. Griffith's code gives no specific civilian work. Arvie Grimes's
  November 1945 Army entry is too late for a pre-OSS occupational claim.
  Albert C. Grimes Jr.'s candidate differs on surname and suffix, so
  no Army occupation is assigned to his filing.
- The two James Grimes filings remain distinct and unresolved. The Polish
  Grimmel/Musioł lead is withheld as an identity candidate; printed grade
  and note remain unchanged. The Grilli publications reviewed describe
  postwar careers, not a reliably documented predecessor to OSS.

Page dispositions: 19 `needs_identity_review`, 13 `requires_archival_review`,
six `occupation_only_found`, three `needs_temporal_review`, three
`documented_prewar_employer_found`, one `verified_employer_found`, and one
`conflicting_sources`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1092_page182_closing` reproduces 38
saved attempts, three affiliations, five claims, 16 claim-source links,
nine source registrations and four Army review decisions. Repeat imports
retained 38 distinct attempts (37 first attempts) and four decisions with
no foreign-key errors. Closing bundle SHA-256:
`9a8582c5208394dc2789538ededc78bbbe9f5c391ae362bf9f7453b1d620a608`.
No authenticated Catalog query or physical personnel-file examination
was part of this review.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,348 of 23,935 | 80.8356% |
| People with verified affiliations | 1,346 of 23,935 | 5.6236% |
| People with verified employer or self-employment evidence | 599 of 23,935 | 2.5026% |
| People assessed for archival follow-up | 18,175 of 23,935 | 75.9348% |

4,587 profiles remain unstarted, 1,259 in progress, and 10,841 require
archival review. There are 713 possible duplicate groups and 605 conflict
profiles. Across the corpus: 34,730 research attempts, 8,980 source
registrations and 5,112 distinct source documents. Claims: 2,070 confirmed,
5,890 high, 3,779 medium, 296 low, 489 conflicting and two unresolved.
An archival assessment does not mean that a physical file was examined.

The frozen public projection contains 23,935 people, 1,529 organizations,
5,480 affiliations, 12,223 public claims and 7,642 public source
registrations. All 67 data assets (152,340,201 bytes) matched the verified
manifest produced independently by the replay and the main database.
Manifest SHA-256:
`24a400abc7ff236a4f805dc255b5329b6e59ecde84abc2791a70848bcaa1027a`.

## Validation and publication

SQLite integrity and foreign keys, 328 Python tests, the production build,
the stratified 200-profile audit, and all 81 browser checks passed. The
browser checks included 30 accessibility checks at three viewport sizes.
Internal links resolved across 25,523 HTML pages, and 53,001 distinct
external URLs were inventoried, not all checked live.
The identifier scan found no unexpected matches across 25,595 deployed-form
artifacts, 12,926 normalized identifiers, and 120 format variants.

[GitHub Pages deployment 46273198121](https://github.com/therealjameswilson/before-oss/actions/runs/46273198121)
succeeded from `b820cf61d69164fbc4e4e1b0eb5b55bde890249b`. Live verification
matched all 67 public files, opened eight core routes and 51 source-register
pages, and checked 45 updated direct profiles plus the previously reviewed
46th page 182 profile. The [independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46273198033)
passed. The [page 183 opening checkpoint](research_batch_1093_opening.md)
is not part of this public snapshot.
