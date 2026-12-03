# Batch 1287: Box 548 college and Army affiliations

Rechecked all **18** Box 548 profiles with a single logged source
inspection supporting a negative disposition. This added a college
affiliation and two military affiliations. Three people still need
their individual chronology resolved, three have only qualified Army
categories, seven need identity review, and five require original-file
work. No civilian employer was established.

## Saint Peter's College

The [1940 Pavonian](https://vufind.saintpeters.edu/pdfjs-flipbook/web/pavonian_1940.pdf#page=33)
lists Lawrence A. Musella as the student yearbook's **comptroller**.
The indexed name and protected reference match an Army card whose
college study and Hudson County location independently fit the
yearbook entry. This documents a student affiliation with Saint
Peter's College, not a paid position, graduation, or a direct route to
OSS. The institution [changed its name to Saint Peter's University in 2012](https://www.saintpeters.edu/news/2012/08/13/saint-peters-college-is-now-saint-peters-university/);
the historical name is used for 1940.

The October 12, 1942 Army card also records the civilian category of
real estate salesperson. It does not name a firm or supply work dates.
Its timing relative to Musella's individual OSS assignment remains
uncertain. His later indexed lieutenant grade does not supply an
enlisted-to-officer chronology.

## Earlier military affiliations and qualified categories

The [Army enlistment extract](https://catalog.archives.gov/id/1263923)
matches Walter W. Muselin and Gerry R. Myers by name and protected
reference. Muselin enlisted on **February 23, 1942** and Myers on
**May 20, 1942**. Both dates are before formal OSS creation and after
the establishment of COI. Neither proves a direct transfer or names a
preceding Army unit. Both printed Muselin rows (335/39 and 335/40)
remain linked to the same person and the same matched card.

The [Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
supports six civilian classifications, none of which names a
workplace or school:

| Person | Card date | Civilian classification |
| --- | --- | --- |
| Walter W. Muselin | February 23, 1942 | Salesperson |
| Lawrence A. Musella | October 12, 1942 | Real estate salesperson |
| Nicholas J. Muza | February 4, 1943 | Furnace worker, smelter, or pourer |
| John C. Myer | September 3, 1942 | Checker |
| Edwin G. Myers | March 11, 1943 | Student |
| Gerry R. Myers | May 20, 1942 | General office clerk |

## Unresolved candidates and archival routing

The [American Institute of Architects entry](https://aiahistoricaldirectory.atlassian.net/wiki/spaces/AHDAA/pages/35774533/ahd1031977)
names architect Robert H. Mutrux and dates AIA membership to 1949.
It does not identify him as the indexed captain or establish the
captain's earlier employer. The distinctive Anthony J. Muzukauskas
Army namesake also lacks a documented commission bridge. The
[Navy rating guide](https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/u/us-navy-abbreviations-of-ww2/c.html)
decodes Earl A. Myers's CSk as Chief Storekeeper; a rating is not a
pre-OSS posting. Emily G. and Emily L. remain separate.

Request Entry A1-224, Box 548, location **230/86/37/04**, using
[printed page 335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335)
or [printed page 336](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=336).
No original personnel file was newly reviewed; prior high and
critical pull priorities were preserved.

## Checkpoint

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with logged source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,975 (8.2522%) |
| Requires archival review | 12,404 |
| Negative-protocol dispositions | 791 |
| Negative dispositions with one nonplanned log | 425 |
| Known commissioned within that one-log group | 48 |

Inspection coverage is not proof of a completed research protocol.
The [coverage report](research_coverage.json) contains separate
claim and status totals. The next full-queue case is Box 549, page
336, row 21. The next commissioned case in this audit is Box 551,
page 337, row 42.

To replay on a writable Batch 1286 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box548-recheck_batch-1287_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay added **18** unique attempt logs, **9** claims (three high
and six qualified medium), and one newly recorded organization.
All **927** Python tests passed. SQLite integrity, foreign keys,
preservation of printed data and memberships, and the scan for
**14** populated protected fields passed. The public site was not
redeployed.
