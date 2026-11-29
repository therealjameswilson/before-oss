# Batch 1093: page 183 research and release audit

All 46 printed page 183 rows have separate, saved first dispositions.
The [opening checkpoint](research_batch_1093_opening.md) covers 13 rows;
this closing review adds the remaining 33.

- David Lawrence Grove's [scholarly chronology](https://sites.krieger.jhu.edu/iae/files/2021/10/The-Currency-Board-Debate-of-the-1940s-1960s.pdf#page=27)
  and [foundation biography](https://grovefound.com/education-for-teachers)
  identify the wartime OSS staff member and document earlier schooling,
  including a Harvard bachelor's degree in 1940. His 1952 doctorate and
  the 1944 date for Federal Reserve work do not establish a pre-OSS employer.
- The [officer-candidate roster](https://nationalinfantrymuseum.org/wp-content/uploads/2018/01/OCS-by-Name.pdf#page=24)
  names Dow S. Grones in class 21-42; an [Army history endnote](https://arsof-history.org/articles/v4n2_wings_over_burma_page_1.html)
  identifies his 1945 wartime report. The roster does not prove an immediate
  OSS transfer. Ohio University's deceased prewar instructor is a namesake.
- The French archival finding aid identifies a Serge Grouchetzky lead
  (GR 16 P 272543), but neither establishes an earlier job nor proves the
  two files represent the same person. Allen W. Grobin's coauthor credit
  is likewise not evidence of employment by the publisher.
- The Armaud/Armond Grondin conflict remains visible. Stanley Grodzicki's
  December 1945 Army entry is too late for an earlier occupational claim.
  Irwin/Irvin W. Grove Jr.'s wartime entry documents a mining occupation
  category, not a named mining or oil employer. The Harry W. and Harry A.
  Grossglaus filings remain separate.

Page dispositions: 17 `needs_identity_review`, 13 `occupation_only_found`,
11 `requires_archival_review`, four `needs_temporal_review`, and one
`conflicting_sources`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1093_page183_closing` reproduces 33
attempts, five affiliations, eight claims, 22 claim-source links, 12 source
registrations and four Army review decisions. Repeat imports retained
33 distinct closing attempts and four applied decisions with zero
foreign-key errors. No authenticated Catalog query or physical
personnel-file examination was made. Closing evidence SHA-256:
`a3577dc95c550467a11599400c8bc549a717bbcbbc6379ce9ac5dbcf75bf9716`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,394 of 23,935 | 81.0278% |
| People with verified affiliations | 1,347 of 23,935 | 5.6277% |
| People with verified employer or self-employment evidence | 599 of 23,935 | 2.5026% |
| People assessed for archival follow-up | 18,219 of 23,935 | 76.1187% |

4,541 profiles remain unstarted, 1,259 are in progress, and 10,852 require
archival review. There are 713 possible duplicate groups and 606 conflict
profiles. Across the corpus: 34,776 attempts, 8,998 source registrations,
and 5,123 distinct source documents. Claims: 2,070 confirmed, 5,892 high,
3,795 medium, 298 low, 490 conflicting, and two unresolved. Archival
assessment does not mean that a physical file was examined.

The public projection contains 23,935 people, 1,531 organizations, 5,497
affiliations, 12,242 public claims and 7,658 public source registrations.
All 67 data assets (152,515,014 bytes) matched the public manifest.
Manifest SHA-256:
`7f8c280d80938e68ea536e707b9e30c70d8eb26384285439700e70b21bbd965c`.

## Validation and publication

SQLite integrity and foreign keys, 335 Python tests, the production build,
the 200-profile audit, and all 81 browser checks passed. The browser checks
included 30 accessibility checks at three viewport sizes. Internal links
resolved across 25,526 HTML pages, and 53,011 distinct external URLs were
inventoried, not all checked live. The identifier scan found no unexpected
matches across 25,598 deployed-form artifacts, 12,926 normalized identifiers
and 120 format variants.

[GitHub Pages deployment 46275375236](https://github.com/therealjameswilson/before-oss/actions/runs/46275375236)
succeeded from `7dbc056ebdddf11e5678d1ff8c942dbea0081f39`.
Live verification matched all 67 public files and opened all 46 updated
direct profiles, eight core routes and 52 source-register pages. The
[independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46275375200)
also passed.
