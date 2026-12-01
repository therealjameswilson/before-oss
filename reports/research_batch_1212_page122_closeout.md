# Batch 1212: page 122 source-inspection closeout

The final **23** outstanding profiles on printed page 122 have a recorded
source inspection and an individual follow-up decision. The full page has
**46** original rows and no inspection gaps. Outcomes: **27** identity
reviews, **7** archival reviews, **8** occupation or status only, **1**
conflict, **1** documented earlier employer, and **2** verified employer
dispositions. No physical personnel dossiers were inspected; an inspected
source does not resolve every prehistory.

- [Şahin Yedek’s study](https://nehrreview.com/sayi/92e8b3f3-7caf-4d00-9f55-00a85cf21008.pdf#page=142)
  identifies **Russell Higginson Dorr** with earlier New York legal practice,
  a 1935 Harvard College graduation and a 1938 Columbia Law School graduation.
  The identity against the indexed lieutenant and all three claims remain
  qualified. No law firm, first wartime day or direct transfer is established.
  A [State Department memorandum](https://history.state.gov/historicaldocuments/frus1951v05/d673)
  corroborates his later Turkey assignment for context only.
- **Joseph E. Doucet’s** candidate requires padding and dates to October 31,
  1945, after OSS closed. No earlier role was transferred. **Victor I. Doucet**
  remains separate with the earlier Army category documented in Batch 1211.
- **Roland W. Dopspn** remains indexed as printed. A possible spelling variant
  is not treated as an identity match. The two Mary Donovan and the two
  Dornish originals also remain separate. The institutional obituary index
  for **Olga J. Dornblatt** supplies a name lead, not an earlier job.

Together with the [opening](research_batch_1210_page122_opening.md) and
[Army and Donovan checkpoint](research_batch_1211_page122_army_and_donovan.md),
these changes add **42** source inspections and **16** cited findings since
the [verified Batch 1209 release](release_batch_1209.md). The site is still
on that release. No new confirmed oil-company employment was found.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,841 / 23,933 |
| Verified named employer | 754 / 23,933 (3.1505%) |
| Verified affiliation or status | 1,846 / 23,933 (7.7132%) |
| Assessed for archival follow-up | 22,901 / 23,933 (95.6880%) |

**1,092** profiles lack a recorded source inspection; the earliest remaining
page is **123** (**40**). Counts by status: **553** verified employer,
**441** earlier employer, **3,548** occupation or status only, **362**
completed, **1,150** no reliable result after protocol, **11,978** archival
review, **3,910** identity review, **258** temporal review, **655** conflicting,
**2** blocked by source access, **235** candidate found, **841** in progress,
and **0** not started. Claim counts: **2,113** confirmed, **6,959** high,
**4,651** medium, **535** low, **514** conflicting, and **5** unresolved.
There are **717** possible duplicate groups, **738** conflict flags, **12,443**
source citations, **7,601** unique documents, and **36,895** claim-to-source links.

All **854** Python tests, SQLite integrity and foreign-key checks passed.
To resume use private
`research/backups/batch1212-page122-closed.sqlite` or replay on the Batch
1211 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page122-closeout_batch-1212_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 123 --limit 50
```
