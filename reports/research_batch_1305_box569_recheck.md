# Batch 1305 — Box 569

Reviewed December 3, 2026. Original NARA RG 226, Entry A1-224,
location **230/86/37/07**. Checked the complete Box 569 segment on
[page 347](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=347)
and [page 348](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=348).
Added replayable outcomes for **24** profiles, including all **17**
single-log negative dispositions. Existing positive findings for Bjarne
Oen and Marbury B. Ogle were not replaced. The latter's printed
“possibly” remains part of the original index.

## Findings and limits

- **Charles Z. Offin:** City College reports art instruction in its
  School of Education in **1933–1936**, art criticism for the
  **Brooklyn Eagle**, and later editing and publishing of
  *Pictures on Exhibit* starting in 1937. A 1939 notice independently
  attributes a February 1936 *Brooklyn Eagle* review to Offin.
  The teaching and criticism are dated prewar work, but the original
  OSS index gives no second link between the artist and the filing.
  Both new affiliations stay qualified. Neither is immediate or the
  last civilian role. [City College Library notice](https://cohenlibrary.ccny.cuny.edu/circumspice/cs55-1.html);
  [The Daily Iowan, image 6](https://dailyiowan.lib.uiowa.edu/DI/1939/di1939-11-07.pdf#page=6).
- **Mildred E. Ogle:** the name and the nonshared original A-prefixed field
  match a **March 5, 1943 Women's Army Auxiliary Corps** entry. The
  contemporaneous civilian category is **laboratory technicians and
  assistants**; the record names no laboratory. The date precedes the
  change to Women's Army Corps, but does not establish when she joined OSS.
- **Thomas A. Ogden:** the matching **June 24, 1943** Army entry records
  the civilian category **general office clerks**. It does not name the
  office, his preceding assignment, or the first OSS date.
- **Ezra G. Ogletree Jr.:** the matching **September 30, 1942**
  Enlisted Reserve Corps card does not date his active-duty or OSS start.
  The civilian category covers **electrical machinery and accessories
  manufacturing, not elsewhere classified**. It is not the adjacent radio
  and phonograph category, and the 1950 electrical-engineering commencement
  program cannot establish the prewar job or employer.
  [Army data and documentation](https://catalog.archives.gov/id/1263923);
  code lists [image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
  and [image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174);
  [Michigan State College commencement](https://onthebanks.msu.edu/recordFiles/162-565-449/S201_1950.pdf#page=10).

Army records were checked against the pinned 9,200,232-record public
bulk snapshot. A successful number comparison with the wrong surname
did not resolve either **John L. Ofax** or **Edward Ogden**. **Marcus R.
Ogden** was kept distinct from a Marcus L. Ogden sergeant lead.
The printed **Lairo** was preserved and its padded comparison returned
no hit. **Dorothy T. Ogata** was not assigned the prior Office of War
Information job documented for her colleagues. **Douglas N. Ogan's**
1948 contracts memo is a postwar identity lead only. The university
minutes confirm a January 1944 Reader appointment for **John F.
Oglevee**, not that it preceded the OSS appointment. No original
personnel jacket was accessed; the individual follow-up questions
remain in the bundle.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Linked original rows | 23,978 / 23,978 |
| Active profiles with research and archival assessments | 23,933 / 23,933 |
| Logged original personnel-file reviews | 8 |
| Profiles with verified employment or self-employment | 793 (3.3134%) |
| Profiles with a verified affiliation | 2,005 (8.3776%) |
| Profiles in the requires-archival-review status | 12,530 |
| Negative-protocol dispositions remaining | 465 |
| Those with only one nonplanned research log | 99 |
| Known commissioned within the one-log group | 2 |
| Citation records / unique source documents | 13,964 / 8,466 |

One recorded inspection is not a completed historical research protocol.
The two coverage percentages count unique people and exclude these
eight medium claims. See [complete confidence and status counts](research_coverage.json).
The next one-log entry is **Box 570, page 348, row 16**; the next known
commissioned entry with the same problem is **page 348, row 23**.

On a writable copy of the Batch 1304 database:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box569-recheck_batch-1305_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay adds **24** unique attempt logs, **8** medium claims and
affiliations, **21** claim-source links, **27** citation records for
**17** newly represented documents, and one new organization. A second
import added no duplicates. SQLite integrity, foreign keys, immutable
source fields, membership, protected-field redaction, **983** Python
tests and all seven automated checks across the 200-profile sample
passed. The [public website release](release_batch_1300.md) remains
Batch 1300; no deploy was made for this review.
