# Batch 1637: COI and OSS roster continuity

Visual review of seven pages of the *Official Register of the United States* recovered **91** appointments, including names missing from the text layer. Cross-checking against the OSS index produced one name candidate for **76** observations, multiple candidates for **2**, and none for **13**. The candidates represent **48** distinct active profiles. These are search matches, not historical identity determinations. Some people appear several times across the editions; James Baxter and Robert Sherwood also each have two separately printed COI positions.

The bounded adjudication recorded **20** individual outcomes and **15** citation-bearing claims. It replaced eight older affiliations without deleting their evidence or revising a protected rank, source row, or personnel-file flag.

- The [May 1942 COI roster](https://www.govinfo.gov/content/pkg/GOVPUB-CS1-9b8a568f52be73c611fdc6f9e12b4648/pdf/GOVPUB-CS1-9b8a568f52be73c611fdc6f9e12b4648.pdf#page=229) identifies [G. Edward Buxton](https://therealjameswilson.github.io/before-oss/people/4004a23d-52bc-5ce6-b450-36238827b287/) as Assistant Coordinator. [His textile presidency](https://riheritagehalloffame.com/Colonel-Gonzalo-Buxton/) remains earlier civilian work, with its exact end date and place in the later civilian sequence unresolved.
- The [research roster](https://www.govinfo.gov/content/pkg/GOVPUB-CS1-9b8a568f52be73c611fdc6f9e12b4648/pdf/GOVPUB-CS1-9b8a568f52be73c611fdc6f9e12b4648.pdf#page=230) identifies [Joseph R. Hayden](https://therealjameswilson.github.io/before-oss/people/5dd07840-484a-5a8d-be2c-4b1b16545ed6/) and [Donald C. McKay](https://therealjameswilson.github.io/before-oss/people/424a424a-9dbb-5ed8-a29c-69aa4c2e9831/) on COI’s Board of Analysts and [Emile Despres](https://therealjameswilson.github.io/before-oss/people/ae91f5d4-44b6-5096-89e9-9f6debbf5a24/) as COI Economics Division chief. Hayden’s university chairship overlapped COI; Despres’s earlier [Federal Reserve work](https://www.trumanlibrary.gov/library/personal-papers/emile-despres-papers) is listed separately.
- The same roster documents [John Ford](https://therealjameswilson.github.io/before-oss/people/7d6735a8-041f-5f74-9a6b-d59f868201d8/) in command of the Field Photographic Division as a lieutenant commander. It is a **military assignment**, not a civilian film job. Later editions corroborate the wartime continuity without supplying an individual transfer day.
- The [1943 OSS roster](https://www.govinfo.gov/content/pkg/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a/pdf/GOVPUB-CS1-c8a32080209c260c6988fbc61590627a.pdf#page=318) supports [Paul J. McDonnell’s](https://therealjameswilson.github.io/before-oss/people/280e3886-14b8-571b-8a70-92bbf4333411/) identity by the same initialized name, grade, and OSS context. His wartime liaison role is not entered as a pre-OSS assignment. The 1944 naval command listing corroborates Capt. Ward P. Davis but does not resolve the adjacent uninitialed Ward Davis index row.
- William A. Kimbel’s predecessor role is visibly qualified. The evidence does not identify a civilian employer. Different ranks, omitted initials, and contradictory service chronology kept several other roster matches unassigned; a patent assignment was not accepted as evidence of Winthrop Mayo’s employer.

| Coverage measure | Count |
| --- | ---: |
| Printed source rows linked | 23,978 of 23,978 |
| Active people with at least one documented inspection and attempt | 23,929 of 23,929 |
| Logged research attempts | 50,143 |
| People with a verified employer | 939 (3.9241%) |
| People with a verified affiliation | 2,537 (10.6022%) |
| Profiles primarily needing archival review | 9,460 |
| Profiles with original personnel-file material examined | 9 |

See [research coverage and claim confidence](research_coverage.md). Roster comparisons do not count as examining indexed personnel jackets.

### Roster provenance

The Civil Service Commission’s editions describe appointments as of May 1, not individual hire or transfer dates. Source geography, when needed for comparison, is the historical state of legal residence, not an employer location. The audit records original page numbers separately from PDF images.

| Edition | Relevant printed pages / PDF images | SHA-256 of GovInfo PDF |
| --- | --- | --- |
| 1942 | 213–215 / 229–231 | `3355e230d16ef268c31d3cf3f835fcd2c355bd43c32b8a777c8fb6e0cd6551aa` |
| 1943 | 301–302 / 318–319 | `94f5a522cfdf9f1c6525ff00343d3b1201ca3db5ac168fae59d32abb1bcd9481` |
| 1944 | 298–299 / 316–317 | `190aecf26a5c388a3cc50686f0bd8f6e98ff44095561b1321f0fb2eda951f827` |

The private review package preserves the full 91-observation transcription, reproducible read-only candidate search, manually scoped evidence bundle, publication decisions, and replay driver. Two independent SQLite replays are checked for idempotence, foreign-key and integrity errors, and changes outside the review scope.

The next roster pass should start with the **28** candidate profiles outside this adjudicated group and the **13** unmatched observations. The unmatched observations may represent people whose files are absent, not people who were absent from COI or OSS. Several COI Foreign Information roles also require checking for continuity into the Office of War Information rather than assuming a transfer into OSS.

### Release verification

The public build produced **26,603** pages. All **seven** checks in the 200-profile stratified data audit passed. The bounded Playwright release suite passed **81** checks, including **30** accessibility checks at desktop, phone, and tablet sizes. The earlier Batch 1636 regression suite passed another **15** cases. Python ran **1,887** tests with one skip and no failures. All **26,675** built artifacts passed the protected-identifier scan.

The 67-asset public manifest SHA-256 is `f375589663507535b72f121c2549bd386a8e2dbd19f74f79c262e2f9e7c37a15`.
