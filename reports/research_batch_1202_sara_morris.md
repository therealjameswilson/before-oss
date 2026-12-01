# Batch 1202: second-pass follow-up for Sara N. Morris

The first evidence-depth check reopens one of six page 330 records
that had recorded searches but no inspected source count. The distinctive
initialized name and unshared Women’s Army Auxiliary Corps prefix as
printed agree with one record in the pinned Army bulk file. The literal
name census returned just that one Sara Morris. The printed index and
Army field were compared without exporting the protected value.

The February 23, 1943 enlistment entry records civilian group
**1-37, stenographers and typists**, verified on physical image 171
of the [Army code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171).
This is a qualified occupation category, not an exact job, named
employer, or immediate pre-OSS role. Box 539 remains the best next
source for her signed work statement and first orders.

The batch adds **1** source review, **1** accepted candidate
decision and **1** medium-confidence claim. **1,291** profiles
still lack a recorded source inspection; **22,642** have one.
All first-attempt, verified-employer, verified-affiliation and
archival-assessment coverage numerators are unchanged. Working
totals now include **4,623** medium claims, **3,520** occupation-only
profiles and **1,155** no-result protocol dispositions. Her archival
priority remains high. This follow-up is not included in the verified
Batch 1201 release.

Resume from private `research/backups/batch1202-sara-morris.sqlite`
or import the bundle and decision on a copy of the Batch 1201 database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page330-sara-morris_batch-1202_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1202_sara_morris.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --limit 25
```
