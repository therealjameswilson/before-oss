# Batch 1154 — Page 244 Army and institutional review

This working checkpoint records **22 first reviews**. It is not a
publication run and does not mark all 22 as fully researched. It
also rejects an incorrect Army candidate for Robert R. Kehoe
(row 13) without changing his existing completed profile.

## Findings

- **Katherine Keene**, row 2, Box 395: The [Greenbelt News Review
  obituary, p. 4](https://www.greenbeltnewsreview.com/issues/GNR20140109.pdf)
  dates her University of Washington graduation to 1940 and her
  Women’s Army Auxiliary Corps enlistment to 1943, before her
  documented OSS duty in England by November. The Schlesinger
  Library’s [uniform](https://schlesinger75radcliffe.org/objects/womens-army-corps-uniform-1943-1945)
  and [intelligence booklet](https://schlesinger75radcliffe.org/objects/little-wooly-book-1944)
  corroborate later Women’s Army Corps service and the OSS identity.
  Neither education nor auxiliary military status is civilian
  employment. The exact transfer and employer remain unverified.
- **Heinz R. Kehl**, **Fred J. Keinath Jr.**, **George W. Keleman**,
  and **Otto C. Keller Jr.** have matched Army records with dated
  civilian categories for meat processing, machine-shop work,
  drafting, and foundry work, respectively. The
  [Army corpus](https://catalog.archives.gov/id/1263923) and
  [period codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  do not name a workplace or date the last civilian job. All four
  claims are qualified because individual first OSS dates are
  unverified. The [Batch 1156 date audit](research_batch_1156_page246_army.md)
  corrected the dates to the 1940s after identifying a
  century-conversion error. The underlying categories and
  qualified assessments did not change.
- **Alexander W. Keer**, row 6, Box 395: the compiled
  [507th Parachute Infantry roster, PDF image 26](https://www.usairborne.be/Roster/ROSTER-507PIR.pdf#page=26)
  agrees with the printed initialized name, captain grade and
  protected officer field. It does not establish when the unit
  assignment began relative to OSS. No pre-OSS military assignment
  is published on this evidence.
- The original page spells **Ricahrd B. Kellam** as printed.
  Richard Boykin Kellam’s legal career is not attached to that
  profile: the protected field retrieves a different Army name,
  and no direct bridge was established.

## QA and coverage

A new suffix-aware census read all **9,200,232** fixed-width records
and checked the SHA-256 of the pinned Army corpus without emitting
any protected fields. It distinguished the three Otto C. Keller
entries: only one also carries the printed Jr. suffix. The page
image confirmed the printed spellings and suffix positions.

The 22 first outcomes are **16 needing identity review**, **4 with
occupation evidence only**, **1 needing temporal review**, and **1
requiring archival review**. The batch added **2 high** and **4
medium** claims, no verified employer, and no terminal negative
result. **665** Python tests passed, including two census tests. All
seven automated checks on the **200-profile** sample passed. SQLite
integrity and foreign-key checks passed.

| Measure | Working database | [Published snapshot](release_batch_1153.md) |
| --- | ---: | ---: |
| Printed rows linked | 23,978 (100%) | 23,978 (100%) |
| Saved research attempts | 21,994 (91.8982%) | 21,970 (91.7979%) |
| Verified named employers | 688 (2.8747%) | 687 (2.8705%) |
| Broader verified affiliations | 1,609 (6.7229%) | 1,606 (6.7104%) |
| Assessed for archival follow-up | 20,747 (86.6878%) | 20,725 (86.5959%) |
| Awaiting first review | 1,939 | 1,963 |

See the [full coverage report](research_coverage.md) for claim and
status counts. The working database currently has **11,050**
citations to **6,582** unique source documents and **716** possible
duplicate groups.

Resume from the private checkpoint
`research/backups/batch1154-page244-army.sqlite` in the active
research folder. Page 244 has **26 of 46** entries with saved first
reviews. Select the remaining rows from that database, not from
a public export of names.
