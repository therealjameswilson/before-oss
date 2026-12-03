# Batch 1286: Box 547 Army enlistments and civilian classifications

All **19** Box 547 negative dispositions with one nonplanned log
were rechecked. Two need review of the individual chronology,
seven have qualified occupational or student status, five need
identity review, and five require original-file research. None
received a named civilian employer.

## Documented military affiliations

The [Army enlistment extract](https://catalog.archives.gov/id/1263923)
matches the nonshared protected references and names in the index:

- **Shady Murray** enlisted in the U.S. Army on **July 24, 1940**.
  The date precedes COI and OSS. The record does not name a
  civilian employer; code 999 remains uninterpreted.
- **John M. Murray** enlisted in the U.S. Army on **May 16, 1942**.
  That predates the formal establishment of OSS but not its
  predecessor COI. The civilian field records a shipping or receiving
  clerk, with no named workplace.

These are two verified earlier affiliations, not direct transfers
or documented final assignments. The [NARA timeline](https://www.archives.gov/research/military/ww2/oss/timeline)
establishes institutional dates only. The separate John W. Murray
filing does not share the evidence for John M.

## Eight civilian categories, no named employers or schools

| Person | Army recording date | Civilian classification |
| --- | --- | --- |
| Joseph Murphy | December 16, 1943 | [Student](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |
| Rex R. Murphy | December 11, 1942, Reserve Corps | [Mechanic or repair worker, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=175) |
| Thomas R. Murphy | June 17, 1943 | [Stenographer or typist](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Warren G. Murphy | August 18, 1942, Reserve Corps | [Electrician](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| Emmett L. Murray | July 14, 1943 | General industry clerk |
| Harry A. Murray | June 9, 1943 | Student |
| James W. Murray | March 11, 1943 | [Lumber worker, raftsman, or woodcutter](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173) |
| John M. Murray | May 16, 1942 | Shipping or receiving clerk |

The matched cards add the documented variants Joseph E. Murphy
and James W. Murray Jr. The Reserve Corps cards do not establish
when Rex or Warren entered active duty. For dates after OSS was
created, the timing of the civilian category relative to individual
OSS entry is uncertain. Code 993 on Robert A. Murray's matched
card stays uninterpreted; it is not evidence of unemployment.

## Locations and unresolved identities

Robert M. Murray and William S. Murray need signed commission or
service evidence; the searchable [1945 Army Register](https://archive.org/details/officialarmyregi1945unit)
did not yield a verified match. William's printed note ends at
“possibly”; it is not a basis for expanding his identity. Keep the
double-u spelling of Lawrence Muurphy and obtain the signed,
letter-prefixed reference from the original. The old Americus
business-directory listing for Emmett L. Murray is a different
generation and is not attributed to the indexed private.

Request Entry A1-224, Box 547, location **230/86/37/04**,
with [printed page 335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335)
or [printed page 336](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=336).
No original personnel file was newly examined in this batch.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,972 (8.2397%) |
| Requires archival review | 12,399 |
| Negative-protocol dispositions | 809 |
| Negative dispositions with one nonplanned log | 443 |
| Known commissioned within the one-log group | 53 |

Source-inspection coverage does not prove completion of the full
research protocol. The [coverage report](research_coverage.json)
contains exact claim and status totals. Next: Box 548, page 335,
row 39 for the full queue or row 41 for commissioned personnel.

To resume, apply to a writable copy of the Batch 1285 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box547-recheck_batch-1286_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **19** unique attempt logs and **10** new claims:
two high-confidence military affiliations and eight qualified
medium-confidence categories. All **924** Python tests passed.
SQLite integrity, foreign keys, and scans for **15** populated
protected fields passed. Printed fields and row memberships
are unchanged. The two military claims link to the existing U.S.
Army organization; its canonical fields are unchanged. The site
was not redeployed.
