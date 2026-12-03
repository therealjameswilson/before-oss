# Batch 1289: Box 550 language training and Army evidence

Rechecked all **27** Box 550 negative dispositions with one
nonplanned log. Two profiles need clarification of their individual
chronology, six have qualified Army categories only, six require
identity review, and thirteen require original-file research. The
batch adds one verified earlier Army affiliation, two dated language
school class entries with uncertain OSS sequence, and eight qualified
civilian categories. No named civilian employer was established.

## Language school: two independently matched students

The [Japanese American Veterans Association registry legend](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=1)
identifies its Z-coded entries as Military Intelligence Service
Language School students. The registry agrees with the OSS index
and Army cards on the exact initialized names and protected
references for both people:

- **Errol M. Nakao**, [Camp Savage, class marked July 1943](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=116).
- **Joe H. Nakata**, [Fort Snelling, class marked August 1944](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=117).

These are class labels, not individual start, graduation, or transfer
dates. The [National Park Service history](https://home.nps.gov/miss/learn/historyculture/langschool.htm)
documents the same school's move from Camp Savage to Fort Snelling
in August 1944. It supplies no individual OSS chronology. The
school is a military training affiliation, not a civilian employer.
The [Charles Nakamura registry entry](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=113)
has a different protected reference and does not name middle initial
M; it was not attached to the indexed Charles M. Nakamura.

## Earlier Army entry and civilian categories

The [Army enlistment extract](https://catalog.archives.gov/id/1263923)
places Joe H. Nakata's Army entry on **August 18, 1941**, after COI
was established but before the formal creation of OSS. His card
records poultry farm work, without a named farm. Neither source
establishes an immediate military predecessor or a direct move to OSS.

| Person | Army record date | Civilian category |
| --- | --- | --- |
| Joseph E. Nadeau | March 4, 1943 | [General farmhand](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172) |
| Donald P. Naetzker | October 16, 1944 | [Student, school unnamed](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |
| Harold E. Nail | July 17, 1944 | [Machinist](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173) |
| Robert J. Naismith | June 27, 1942 | [Inspector, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=175) |
| Charles M. Nakamura | May 12, 1943 | [Athlete, sports instructor, or sports official](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Errol M. Nakao | March 24, 1943 | Stenographer or typist |
| Joe H. Nakata | August 18, 1941 | Poultry farmhand |
| Peter T. Namkoong | February 14, 1945 | Semiprofessional occupation, not elsewhere classified |

Except for Nakata's 1941 category, the recording dates follow the
creation of OSS and do not establish when the work or study occurred
relative to a person's first OSS assignment. The later [Honolulu
recording review](https://archives.starbulletin.com/2001/04/06/features/records.html)
does not establish a wartime music job for Nakao.

## Identity and archival follow-up

The April 1945 [OSS travel order](https://www.historyofjapaneseinny.org/wp-content/uploads/2024/05/OFFICE-OF-STRATEGIC-SERVICES-1.pdf#page=11)
omits Edward Nakamura's middle initial. The other differently
initialized registry names do not verify that he is Edward S.
Nakamura. The [Greek Group VII roster](https://ossog.info/personnel.html)
supports Gust/Gus Nanos's wartime OSS association, not his preceding
work or unit. Neither the famous George Nakashima biography nor
the differently initialized or later registry entries are accepted
as the indexed George K. Nakashima's history.

Request Entry A1-224, Box 550, location **230/86/37/04**, on
[printed p. 336](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=336)
or [printed p. 337](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=337).
Do not interpret Thomas G. Nader's numeric rank-column entry as a
grade. No original jacket was newly reviewed.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,978 (8.2647%) |
| Requires archival review | 12,420 |
| Negative-protocol dispositions | 749 |
| Negative dispositions with one nonplanned log | 383 |
| Known commissioned within the one-log group | 48 |

The two class entries are excluded from the default verified
pre-OSS affiliation count until personal chronology is documented.
Source inspection is not equivalent to completion of the full
research protocol. The [coverage report](research_coverage.json)
gives separate claim and status counts. Next: **Box 551, printed
page 337**, row 29 for the full queue or row 42 for commissioned
personnel.

Apply to a writable Batch 1288 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box550-recheck_batch-1289_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **27** unique attempt logs and **11** claims
(three high and eight qualified medium). All **933** tests passed.
SQLite integrity, foreign keys, printed data, row memberships,
organization preservation, and the scan for **13** private
fields passed. The public site was not redeployed.
