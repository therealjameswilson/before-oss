# Batch 1063: page 153 research and release audit

Reviewed November 28, 2026 (America/New_York).

## Evidence and scope

- The frozen index page has 46 printed rows, all linked to separate active
  person entities in Boxes 246–247. Three received reviewed first attempts in
  the [opening checkpoint](research_batch_1063_opening.md); the other 43
  received reviewed first dispositions in this pass. The page now has 27
  archival-review, 13 occupation-only, five identity-review, and one verified
  employer disposition. None is marked `no_reliable_result_after_protocol`.
- Private comparison with the complete, hash-checked 9,200,232-record Army
  enlistment file returned 15 nonshared, name-agreeing hits for 16 eligible
  rows. An exact identifier for Robert A Fowler returned no hit; this says
  nothing about his employment. The other 13 hits beyond the opening research
  add qualification-only civilian occupation observations, with codebook
  locators and no named employer, work dates or inferred OSS transfer. Philip
  Frances's `T-3` remains in the cell in which it was printed. Separate exact
  identifier matches for Leo and Philip Frances are not a merge or a kinship
  finding.
- Chris Fragos's signed 1943 letter and April 1942 reports (RG 226, Entry 210,
  Box 369, WN14333), alongside D. G. Stampados's office chronology (WN10850,
  § 8), support a February 1942 government assignment with the Coordinator of
  Information before OSS was created. The Greek Seamen's Union was the focus
  of work and is not identified as his employer. No appointment or payroll
  terms are inferred. Bruno Q. Fox, Arthur R. Frackenpohl and Rosamond Frame
  retain the respective employment, student and professional-affiliation
  findings described in the opening checkpoint.
- Robert E. Foye's nonshared Army match gives an occupation category and
  disagrees in residence and birth year with the Maine student namesake.
  The named university is withheld. A comparison with page 154 kept three
  similar Joseph Franchenstein/Franckenstein/Frankenstein records apart: the
  different identifiers in Box 247 are not spelling variants of one number,
  so the sourced 87th Infantry biography is withheld from public profiles.
  The Mary B. Fowler, John T. Fox and Kenneth G. Framsted leads also remain
  below the public threshold. The cited documents and reasons are saved, not
  promoted to employment claims.
- All 43 new reviews included the original index, exact-name discovery,
  searches scoped to NARA, CIA and Library of Congress domains, and dated
  occupation/directory discovery. The targeted LoC API run made one request
  that timed out; the error is separately checkpointed and is not a negative
  source finding. No authenticated NARA request was made. Missing digital
  evidence and remaining identity work are routed to the private pull queue.

## Reproduction and coverage

Regenerate the final review bundle with
`python3 -m scripts.generate_batch1063_page153_bundle`. The bundle SHA-256 is
`74b88f8718aa9dfdc04f331b4a7fcfe1d1daa05fc4c15370996505cc485c0591`.
Two disposable import replays and the canonical import each applied 17
source registrations, two organization registrations (one reused), 15
affiliations (one private), 19 claims (five private), 67 claim/source links,
43 updates and 43 review checkpoints. The opening and Meigs follow-up bundles
are separate and replayable. No original index rows were changed.

- Index: **23,978/23,978 linked rows** (100%). Research attempted:
  **18,035/23,935** people (75.3499%). Verified affiliation: **1,265/23,935**
  (5.2851%). Verified employer: **579/23,935** (2.4191%). Archival disposition
  assessed: **16,916/23,935** (70.6747%).
- Still not started: **5,900**; in progress: **1,262**; specifically requiring
  archival review: **10,537**; needing identity review: **657**. The database
  holds 33,411 attempts and 8,421 sources across 4,740 unique documents.
  Counts by all statuses, confidence, categories and conflict are in
  [`research_coverage.json`](research_coverage.json).
- Next untouched cohort: PDF page 154, 46 people. The neighboring duplicate
  comparison is not counted as completing research on that page.

## Verification

- SQLite integrity and foreign-key checks, all seven gates of the
  200-profile automated audit, and public manifest verification passed.
- The public projection has 23,935 profiles, 1,442 organizations, 4,988
  affiliations, 7,113 sources, and 11,688 claims. The 67-asset manifest
  covers 146,117,373 bytes; manifest SHA-256:
  `fa0b34ff5f05c88cd4702d95451c47eafb12fdb0d412e193807ce5a27dc0835a`.
- All 167 Python unit tests and 12 focused desktop, phone and tablet browser
  checks passed. The project-path build generated 25,433 pages and all
  internal links resolved. The 52,641 unique external URLs were inventoried,
  not individually checked. The redaction audit checked 25,505 public files
  against 12,926 normalized service identifiers and 120 formatting variants
  with zero unexpected matches.
- GitHub [Test](https://github.com/therealjameswilson/before-oss/actions/runs/46223342863)
  and [Deploy GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46223342801)
  both passed for commit `9f8b34afd295a46dd11ee89331850c3f64d0f38e`.
  Live verification matched all 67 manifest assets, eight core routes, 48
  source-register pages and all 48 updated profiles (46 on page 153 and two
  on page 315). The oil-company directory remains reachable.
- The unpublished [Batch 1064 opening checkpoint](research_batch_1064_opening.md)
  is separately saved; its numbers are not included in this site's totals.
