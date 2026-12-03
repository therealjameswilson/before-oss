# Batch 1297: Box 561 enlistments and occupation clues

Rechecked **23** filings on printed page 343 with one prior nonplanned
research log. Eight now explicitly require archival review, eight need
identity review, five have occupation-only results, and two need
temporal review. No new employer was verified.

## Evidence and limits

The [printed index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=343)
gives **Box 561, 230/86/37/06** for all 23. The rendered image reads
**Pvt** for Henry R. Nieman, not Pfc as stated in an earlier note.
It reads **Capt-** for Joseph Nigro, preserving the punctuation and
not assigning a branch based on the grade. Toshio's surname is
printed **Nimomiya**.

Seven [Army enlistment records](https://catalog.archives.gov/id/1263923)
agree on the indexed name and exact nonshared protected reference.
The [Army classification manual](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
gives the category readings. No protected value is reproduced.

| Indexed name | Army entry date | Reported civilian category (no employer or school named) |
| --- | --- | --- |
| Robert B. Nielsen | April 10, 1943 | Student |
| John E. Nightingale | October 9, 1943 | General office clerk |
| Nils C. Nilson | June 3, 1943 | General office clerk |
| Donald H. Niven | September 2, 1942 | Student |
| Howard D. Nixon | May 12, 1943 | Salesperson to consumers |
| William B. Nixon | April 9, 1942 | Railroad or carshop mechanic or repairer |
| George J. Niznansky | March 23, 1942 | Assayer, chemist, or metallurgist |

Only the last two Army entries predate the [June 13, 1942 establishment of OSS](https://www.archives.gov/research/military/ww2/oss/timeline).
These are named earlier Army affiliations, not documentation of a
specific unit, transfer or immediate predecessor. Neither code proves
a last civilian employer. The other five cards do not resolve the
order of the recorded civilian activity and each person's OSS appointment.

The printed prefixed field for Behe N. Nishimura had no hit in the
pinned Army extract. One seven-digit field produced a different
name only with zero-padding and was rejected. The [Granada
Pioneer](https://downloads.densho.org/ddr-densho-147/ddr-densho-147-3-mezzanine-b3746ab05f.pdf#page=5)
names Toshio **Ninomiya** in a dairy-work item. No independent
evidence connects that spelling or job to the indexed person.
The 1940 radio and 1956 engineering listings for Verne F. Nipper
also lack an independent bridge to his OSS filing. No original
personnel jacket was inspected.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,991 (8.3191%) |
| Requires archival review | 12,473 |
| Negative-protocol dispositions | 609 |
| Negative dispositions with one prior nonplanned log | 243 |
| Known commissioned within the one-log group | 27 |

Documentation of an inspection is not evidence that the entire
protocol was completed. [Exact confidence, status and category
counts](research_coverage.json) are generated from SQLite. The next
all-personnel one-log filing is **Box 562, page 343, row 35**;
the first known commissioned filing in that queue is **row 37**.

Import into a writable copy of the Batch 1296 checkpoint to resume:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box561-recheck_batch-1297_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The import added **23** unique review logs, **nine** claims
(two high and seven medium), and **34** claim-to-source links.
Replaying it added no duplicates. SQLite integrity and foreign keys
passed; printed fields and source-link membership were unchanged.
Identity-evidence annotations were updated on the seven matched filings.
The full Python suite ran **957 tests**, all passing. The
public website was not rebuilt or redeployed in this batch.
