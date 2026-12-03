# Batch 1285: Box 546 occupational evidence and original-file routes

All **24** Box 546 negative dispositions with one nonplanned log
were rechecked. Two now have a qualified occupational category,
ten need identity review, and twelve require archival work.
No named employer, original personnel-file inspection, or entity merge was added.

## Matched Army records

The [Army enlistment extract](https://catalog.archives.gov/id/1263923)
and the OSS index agree on the names and protected references of
Tadao Murata and Augustine J. Murphy. The civilian fields were
checked against the rendered Army manual.

| Person | Recording date | Civilian category, not employer |
| --- | --- | --- |
| Tadao Murata | August 17, 1944 | [Bookkeeper or cashier, except bank cashier](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Augustine J. Murphy | November 18, 1942 | [Cook, except private households](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172) |

Both dates postdate formal OSS creation. The Army cards do not date
the civilian work, identify a workplace, or establish when either
person joined OSS. Both findings remain qualified. A separate
Ted/Tadao Murata wartime biography lacks independent linkage to
this filing and was not attached.

## Namesakes and original files

The [1942 Dartmouth War Directory](https://archive.dartmouthalumnimagazine.com/article/1942/8/1/dartmouth-war-directory)
lists John T. Munroe as a second lieutenant in the Army. That
entry does not establish identity with the index's John Munroe
listed as a naval lieutenant commander. [Harvard's track record book](https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/gocrimson.com/documents/2021/12/10/Men_s_Outdoor_track_2021.pdf#page=22)
places Vernon Munroes in two different classes. Neither can be
assigned the indexed lieutenant's file on that evidence alone.
Army name-band entries for Roy L. Mundy and Charles H. Murphey
likewise lack a commission or other filing link.

Kanryo Murakami appears in a [wartime train list preserved at UC Berkeley](https://digicoll.lib.berkeley.edu/record/172514/files/cubanc6714_b255r08_0030.pdf#page=8),
but the shared name alone does not identify the index filing
or establish a job. Benk Murayame's printed spelling remains
unchanged; a similar translator's name is an unconfirmed lead.
Common-name candidates are not treated as resolved individuals.

Request Entry A1-224, Box 546,
[printed page 334](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=334)
or [printed page 335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335).
Use location **230/86/37/02** for Charles H. Murphey and
**230/86/37/03** for the other 23 selected rows. Each reviewed
profile has a file-specific question. None is marked as having
had its original jacket opened.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,970 (8.2313%) |
| Requires archival review | 12,394 |
| Negative-protocol dispositions | 828 |
| Negative dispositions with one nonplanned log | 462 |
| Known commissioned within the one-log group | 55 |

Source inspection is not evidence that every protocol requirement
was met. The [coverage report](research_coverage.json) records the
exact claim and status totals. Next: Box 547, page 335, row 12
for the full queue or row 32 for commissioned personnel.

Apply to a writable copy of the Batch 1284 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box546-recheck_batch-1285_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay produced **24** unique attempt logs and **2** qualified
medium claims. All **921** Python tests passed. SQLite integrity, foreign keys, and the check of
**10** populated protected fields passed. Printed index data, row
memberships, and canonical organizations were unchanged. The site
was not redeployed.
