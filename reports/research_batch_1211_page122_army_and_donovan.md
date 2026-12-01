# Batch 1211: page 122 Army evidence and James B. Donovan

This working checkpoint adds **17** source inspections and **10** cited
findings (**3 high**, **7 qualified medium**). It preserves the earlier
review decisions in the audit trail and explicitly re-adjudicates **16**
Army candidates: **8** accepted, **6** held as plausible, **1** probable
and **1** unresolved conflict. No original row or identity was merged.

**James Britt Donovan** is the commander indexed as James B., distinct
from James E. Donovan, James R. Donovan and William J. Donovan. The
[Hoover collection](https://digitalcollections.hoover.org/objects/63369/james-b-donovan-papers)
dates his civilian Office of Scientific Research and Development work to
1942–1943 and his OSS legal role from 1943. John Q. Barrett’s [career
account](https://blackstonetoday.blogspot.com/2015/11/?version=19.1.0.28)
explicitly describes his leave from the civilian agency upon assignment
to OSS. That makes OSRD both the immediate documented affiliation and
the last documented civilian employer before his commissioned service.
Hoover gives the title *associate general counsel*, while the
[Harvard account](https://hls.harvard.edu/today/star-negotiator-law-school-event-highlights-james-b-donovan-alum-center-cold-war-drama/)
uses *assistant general counsel*. The sources do not date a promotion,
commission day, or end of payroll. Barrett’s identification of the
earlier law firm, Townley, Updike and Carter, is qualified; Harvard Law
School’s class of 1940 is a separate student affiliation.

The Army findings are two student categories and five civilian work
categories, not named employers. The student records follow the verified
May 1943 instruction and do not identify schools. Victor I. Doucet’s
July 1941 textiles record predates OSS; the other published Army-coded
records do not establish first OSS dates. The December 1945 James E.
Donovan card is too late to establish earlier work. The Do Ley card is a
substantive mismatch for John E. Dooley; the punctuation-only Guido
D’Orazio case is separate. No new oil-company employment was verified.

| Working coverage | Count |
| --- | ---: |
| Linked printed index rows | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,818 / 23,933 |
| Verified named employer | 754 / 23,933 |
| Verified affiliation or status | 1,846 / 23,933 |
| Assessed for archival follow-up | 22,878 / 23,933 |

**1,115** profiles lack a recorded source inspection (**23** on page 122).
All claims: **2,113** confirmed, **6,959** high, **4,648** medium, **535**
low, **514** conflicting, **5** unresolved. There are **12,438** source
citations, **7,597** unique documents, **36,886** claim-to-source links,
**717** possible duplicate groups, and **738** conflict flags. SQLite
integrity and foreign keys passed, as did **854** Python tests. The
[verified Batch 1209 website](release_batch_1209.md) is unchanged.

Use `research/backups/batch1211-page122-army.sqlite`, or replay on a copy of
the Batch 1210 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page122-army-and-donovan_batch-1211_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1211_page122_army.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 122 --limit 50
```
