# Batch 1089: page 179 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows remain
separate and have a saved first research disposition; 11 were saved in the
[opening checkpoint](research_batch_1089_opening.md). A first disposition
is not proof that the person's prehistory is resolved.

- The [1944 OSS Personnel Board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  identify the Navy public-relations assignment that immediately preceded
  Edward J. Green's OSS assignment. The board also documents his earlier
  work in industrial-relations consulting without identifying an employer.
  The proceedings give Everett M. Greaser's Army-to-OSS chronology, while
  the [1938 National Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-West-Virginia-1938-PDF-Book.pdf)
  documents a separate earlier unit and grade. Neither a civilian employer
  nor Greaser's last specific Army unit is asserted.
- Stanley Graze's earlier civilian and government entries remain qualified
  from the [translated Vassiliev notebook](https://www.wilsoncenter.org/sites/default/files/media/documents/publication/Yellow_Notebook_No.2_Translated1.pdf#page=45)
  and are excluded from verified-employer counts. No immediate role or
  last civilian employer is inferred.
- The closing review links four Army entry records and their civilian
  categories. Louis L. Greco's textile fabrication, Howard W. Green's
  driver category, Louis Green's shipping or receiving category and Henry
  L. Greenbaum's bookkeeper or non-bank cashier category name no employer.
  The Army rendering of Howard Green omits the indexed middle initial;
  the given name, surname and nonshared protected field agree.
- The [Hoover board roster](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8)
  leads to an Eleanor Greco civilian interview, but the interview page
  was not accessible. The [106th Infantry Division Association roster](https://106thinfdivassn.org/roster106/rosterg.html)
  gives a Henry Grdich lead without establishing the OSS identity or
  sequence. Both remain privately cited leads, not public assignments.
  The two Robert H. Green entries remain distinct: only the first says
  USNR and the common name, grade and box do not establish duplication.

Page 179 dispositions: 19 `needs_identity_review`, 12
`occupation_only_found`, 12 `requires_archival_review` and three
`needs_temporal_review`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1089_page179_bundle` recreates 35 closing
attempts, four affiliations, six claims, 20 claim-source links, six source
registrations and four Army identity decisions. Two disposable replays
retained 35 distinct attempts and four decisions. Bundle SHA-256:
`35f353b4933648ebf7d13319779be7a89c3e470cba7ab4cb6b3cba5fd04df43e`.
No authenticated Catalog request or physical personnel-file examination
was part of the batch.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,212 of 23,935 | 80.2674% |
| People with a verified affiliation | 1,339 of 23,935 | 5.5943% |
| People with a verified employer or self-employment finding | 595 of 23,935 | 2.4859% |
| People assessed for archival follow-up | 18,047 of 23,935 | 75.4000% |

There are 4,723 unstarted profiles, 1,259 in progress, 10,800 requiring
archival review, 713 possible duplicate groups and 603 conflict profiles.
Across the corpus there are 34,593 attempts, 8,920 source registrations
and 5,078 distinct source documents. Claim counts: 2,069 confirmed, 5,876
high, 3,741 medium, 290 low, 487 conflicting and two unresolved.
Archival assessment does not mean that a physical file was examined.

The public projection contains 23,935 profiles, 1,519 organizations,
5,427 affiliations, 12,168 claims and 7,587 source registrations.
All 67 public data assets (151,754,669 bytes) match the frozen manifest.
Manifest SHA-256:
`139667bba5a11537ba1c11ccc7f89c7d781ce158394e6347c561a49a9ea5e308`.

## Validation and publication

SQLite integrity, foreign keys and the stratified 200-profile audit passed.
All 305 local Python tests passed, including the batch-specific checks.
The archived Batch 1062 test now resolves the existing private database
link before opening it read-only. The production build and all 81
browser checks passed, including 30 accessibility checks across three
viewport sizes. Internal links resolved across 25,513 HTML pages;
52,971 distinct external URLs were inventoried, not all checked live.
The public identifier scan found no unexpected matches across 25,585
deployed-form artifacts, 12,926 normalized identifiers and 120 format
variants.

[GitHub Pages deployment 46266662261](https://github.com/therealjameswilson/before-oss/actions/runs/46266662261)
succeeded from `2bd266d128a6c99c87bee133ccef6c8a6aec024e`. Live verification
matched all 67 data assets to the pinned release, opened eight core routes
and 51 source-register pages, and checked all 46 reviewed direct profiles.
The [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46266662301)
is separate from Pages deployment. The [page 180 opening checkpoint](research_batch_1090_opening.md)
is not part of this release.
