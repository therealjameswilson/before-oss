# Batch 1145 — page 235 documentary and military pathway checkpoint

The two evidence bundles add **12 first case reviews**, with **12
high-confidence claims** and **39 claim-to-source links**. Together with
the [opening checkpoint](research_batch_1145_page235_opening.md),
**17 of 46** page 235 people have initial case outcomes. The other **29**
are still in the first-review queue. This is a working checkpoint, not
a live release or a claim of completed file or research protocols.

- **Betty L. Johnstone:** The struck-through unidentified label and
  corrected comment (iii) in the
  [declassified VENONA reissue](https://afghanistan.wilsoncenter.org/sites/default/files/media/documents/article/Venona-New-York-KGB-1941-42.pdf#page=59)
  supply Betty Lloyd Johnstone, June 8 entry into the organization
  typed as C.O.J., and a September 10, 1942 transfer to OSS. Read
  C.O.J. as the Coordinator of Information in context.
  [NARA's agency history](https://www.archives.gov/research/guide-fed-records/groups/226.html)
  puts the institutional change on June 13. The reported personal
  transfer date is not an order, the exact last COI workday, or a
  claim about her civilian employer.
- **Frank H. Jonas:** His
  [1944 first-person account](https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1944_APR.pdf#page=43)
  names seven dated earlier jobs, including his appointments at the
  University of Southern California and the University of New Mexico.
  The pinned Army file links the printed field and initials and agrees
  on birth year and New Mexico geography. The
  [1941 appointment notice](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5A64452CDACCE6EB16F35C0CFACC4A26/S0003055400041691a.pdf/personal_and_miscellaneous.pdf#page=6)
  corroborates the university sequence but gives a different middle
  initial. The UNM start predates OSS; its end, the meaning of the
  December 1943 Army observation relative to the published account, and
  the final pre-service and pre-OSS roles remain open. The nonspecific
  Army occupation is not substituted for the documented teaching posts.
- **George E. Jonas:** The printed `Geoge` remains intact. The
  [foundation history](https://lajf.z2systems.com/np/viewDocument?id=4028e48c50ad4aba0150b40b2c4700ad&orgId=lajf)
  names him, cites dated correspondence, links the same person to OSS,
  and describes his running the felt manufacturer Pellissier Jonas and
  Rivet in 1929. [U.S. Patent 2,432,207](https://patents.google.com/patent/US2432207A/en)
  corroborates the U.S. company name, not his personal dates. The
  nonprofit founder role began in 1930 and reportedly continued during
  his OSS work. It is an affiliation, not a salaried job or a proven
  immediate predecessor.
- **Geoffrey M. Jones:** The
  [Princeton class memorial](https://www.princeton.edu/~paw/archive_new/PAW07-08/03-1024/memorials.html)
  gives the sequence: 1942 graduation, a commission and assignment with
  the 82nd Airborne Division, then a transfer to OSS in 1944.
  [Army and OSS papers](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=95)
  independently join the full name and rank to wartime OSS records.
  The division is the immediate military assignment; university study
  is earlier student status. No civilian employer or exact transfer
  day is inferred.

The six outstanding exact Army hits from the opening comparison are
now adjudicated: **one accepted**, **one conflicting**, and **four
retained as probable**, without publishing their civilian codes. The
Richard E. Jolly field names Eugene Jolly in the Army record and the
record remains contested. The named civilian work in the Cornell
memorial for Otto Matthijs Jolles and a wartime signed shipboard letter
by James A. Jolicoeur remain leads rather than accepted work histories.

## SQLite snapshot

| Measure | Count |
| --- | ---: |
| Source rows represented | 23,978 / 23,978 |
| Active profiles | 23,933 |
| People with saved non-planned research attempts | 21,624 (90.3522%) |
| Awaiting a first review | 2,309 |
| Verified named employer evidence | 671 (2.8037%) |
| Verified broader affiliation evidence | 1,559 (6.5140%) |
| Assessed for archival follow-up | 20,359 (85.0666%) |
| Requires archival review status | 11,458 |
| Possible duplicate groups / people with conflicts | 716 / 645 |
| Citation entries / unique source documents | 10,619 / 6,272 |

Across all claim types, the checkpoint has **2,099 confirmed**, **6,449
high**, **4,071 medium**, **531 low**, **509 conflicting**, and **5
unresolved** claims. These counts are not employer counts.

SQLite integrity and foreign-key checks, **599** Python tests, the
stratified **200-profile** audit, and public-data privacy checks passed.
The staged data contains all **23,933** profiles across **26** shards.
The four changed evidence profiles were checked explicitly for
immediate versus earlier roles, the absence of asserted last civilian
employers, and preservation of the original `Geoge` spelling. The private
pull list has **23,454** source-row requests and the attempt export has
**37,113** records. No production website was published in this checkpoint.

## Resume

The final private snapshot for this checkpoint is
`batch1145-page235-pathway.sqlite`. To replay into a copy of the
[opening checkpoint](research_batch_1145_page235_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page235-documentary_batch-1145_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1145_page235_documentary.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page235-pathway_batch-1145_2026-11-30.json
```

Continue the unresolved first-review queue on printed page 235; retain
separate original-file follow-ups for the dated but incomplete cases.
