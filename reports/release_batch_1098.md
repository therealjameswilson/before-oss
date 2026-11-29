# Batch 1098: page 188 research and release audit

All 46 printed page 188 filings have a saved first disposition and remain
separate: six in the [opening checkpoint](research_batch_1098_opening.md)
and 40 in this closing review. This is first-review coverage, not a claim that
every identity, civilian employer or sequence is resolved.

- The index prints Haiden in the family-name column and Ritchie in the
  given-name column. The [1943 Dartmouth war directory](https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory)
  and [Dartmouth’s retrospective](https://archive.dartmouthalumnimagazine.com/article/1998/9/1/deaths)
  support the display correction to Haiden Ritchie. The two printed cells,
  original name order and person ID were retained. Dartmouth student roles
  and the 1943 Army listing are separate; later advertising jobs are excluded.
- [WICC’s station booklet](https://www.worldradiohistory.com/Archive-Station-Albums/WICC-Bridgeport-CT-1940-B.pdf)
  credits George Haig as a radio-program author and identifies him as an
  Army Reserve captain. A [USC Shoah Foundation profile](https://www.teachingwithtestimony.com/sites/default/files/resources/TeachingWithTestimony-MS_Activity-Reconciliation_Healing.pdf)
  describes earlier work in art and rug dealing. Neither names his payroll
  employer, confirms self-employment or dates the first OSS transfer.
- [BYU’s finding aid](https://archives.lib.byu.edu/agents/people/6998) and
  [the missionary register](https://history.churchofjesuschrist.org/chd/individual/delbert-ray-hales-1916?lang=en)
  document Delbert R. Hales’s assignments in Germany, university studies and
  Army pathway into OSS. His Army civilian code identifies an actor category
  without naming a theater, studio or employer.
- Edward W. Haines has a protected-field match with a character missing
  from the Army surname; the observation is qualified and not a spelling
  change. The Hainaut/Hainault near-match and Halfman professional-sports
  sources remain private leads, not jobs assigned to those profiles.
- Page 188 does not add a verified named employer. John W. Halderman’s
  Astoria legal-practice lead still needs an independent period match.
  The Glen Cuthbert and Glenn F. Hall entries remain separate.

Page dispositions: 22 `needs_identity_review`, 12 `occupation_only_found`,
10 `requires_archival_review`, one `needs_temporal_review`, and one
`conflicting_sources`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1098_page188_closing` reproduces 40
attempts, 14 affiliations, 16 claims, 61 claim-source links, 21 source
registrations, six Army decisions and one entity-only display decision.
Replay matched all 40 identifiers against the exact first-review queue,
left one attempt per person, retained the printed Ritchie fields, and
passed SQLite integrity and foreign-key checks. No authenticated Catalog
requests or physical personnel-file examinations were made.

- Evidence SHA-256: `5c936271e3190278eafa3544cadae7ad4eb017b68858d0ddb5a8b7a7a4487ff9`.
- Decision CSV SHA-256: `2124075ee7152266f6a52a97d13ae69882f1de663383b1a7653646f6b618a4ea`.

| Release measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,622 of 23,935 | 81.9804% |
| People with verified affiliations | 1,363 of 23,935 | 5.6946% |
| People with verified employer or self-employment evidence | 602 of 23,935 | 2.5151% |
| People assessed for archival follow-up | 18,441 of 23,935 | 77.0462% |

4,313 people await a first review, 1,259 are in progress and 10,897
require archival review. The database contains 35,004 attempts, 713 possible
duplicate groups, 617 conflict profiles, 9,134 source registrations and
5,209 distinct source documents. Claims: 2,073 confirmed, 5,921 high,
3,855 medium, 308 low, 501 conflicting, two unresolved. Archival assessment
does not mean file examination.

The public projection contains 23,935 people, 1,542 organizations, 5,586
affiliations, 12,345 public claims and 7,770 public source registrations.
All 67 public data assets (153,617,844 bytes) match manifest SHA-256
`482192725271937e52048b911c3637e5a0681ff9f3a441d45d867e175542df84`.

## Validation and publication

All 370 Python tests, the 200-profile stratified audit, the Pages base-path
build, and 78 browser checks passed, including 30 accessibility checks.
Internal links resolved across 25,537 HTML pages; 53,075 distinct external
links were inventoried, not all checked live. An identifier audit checked
25,609 deployable artifacts against 12,926 normalized identifiers and 120
variants with no unexpected matches.

[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46286231657)
succeeded for `c69018f96c4b83ec6f7cf8dff3bfaa141abe2b60`. The live verifier
matched the manifest hash and verified all 67 data assets (153,617,844
bytes), eight core routes (including Oil Companies), 52 source-register
pages and all 46 page 188 profile URLs against the release. The
[separate automated test run](https://github.com/therealjameswilson/before-oss/actions/runs/46286231637)
was still in progress at the time of live verification.
