# Batch 1203: direct source review after discovery

This batch adds **23** documented source inspections to profiles that
previously had only searches or saved leads. It records **19** Army
candidate decisions (**7** accepted, **10** held, **2** rejected) and
**7** cited occupation categories (**4 high**, **3 qualified medium**).
No source names an employer for these findings.

- **Page 142:** all **17** exact-field profiles were inspected using the
  original and pinned Army records. Earlier dated entries record mining
  engineering for Elmer T. Faulkner, stationary engineering for Roger C.
  Fearon, aircraft-building work for Charles L. Fegley, and sales-clerk
  work for Richard H. Fehrenbach. Other entries record plumbing/gas/steam
  fitting, miscellaneous manufacturing, and shipping/receiving; their
  relationship to first OSS service is uncertain. The codes do not
  identify a company, factory, building, or specific product. Do not
  count mining engineering or gas fitting as oil-company employment.
  Frederick/Frederic and Fauls/Faulls are plausible spelling leads; the
  two Faulls Army records are not independent confirmation of the spelling.
  Direct name conflicts for Charles W. Fealtman and Sidney Feinstein
  transfer no work or military dates.
- **Page 330:** the remaining five search-only dispositions have an
  original-index and Army source check. Charlotte Morrill and Frances
  C. Morrison have postwar namesake/candidate leads that do not prove
  wartime identity. Ethel V. Morris, Jacquelyn P. Morris, and Elbie E.
  Morrison are referred to Box 539. Elbie's exact no-match in the Army
  file is not evidence of no military service. Civilian grade strings
  are not assignments or named workplaces.
- **Page 122:** a protected field and printed initial match one July
  1943 Army entry for Mary A. Donovan, but two literal Army names agree
  on the initial and the enlistment record does not prove the indexed
  second lieutenant's commission. The candidate is held, with the
  separate Mary G. Donovan dossier intact.

| Coverage measure | Working count |
| --- | ---: |
| Printed original rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a first attempt | 23,933 / 23,933 (100%) |
| Active profiles with at least one recorded source inspection | 22,665 / 23,933 |
| Verified named employer | 749 / 23,933 (3.1296%) |
| Verified affiliation or other eligible documented status | 1,831 / 23,933 (7.6505%) |
| Archival follow-up assessed, not necessarily inspected | 22,731 / 23,933 (94.9776%) |

Of **1,268** remaining inspection gaps, **965** are in progress,
**274** have candidate leads, **27** need identity review, and **2**
are marked conflict. None has an existing no-result protocol
disposition. The page 144 exact-field cohort is the next high-value
batch. Other profiles with inspected sources still require historical,
identity, and archival follow-up.

Working statuses: **0** not started; **968** in progress; **280**
candidate found; **3,806** identity review; **258** temporal review;
**551** verified employer; **438** documented earlier employer;
**3,527** occupation only; **649** conflicting sources; **1,150**
no reliable result after protocol; **2** access blocked; **11,942**
require archival review; **362** completed. Claim grades: **2,113**
confirmed, **6,936** high, **4,626** medium, **535** low, **514**
conflicting, **5** unresolved. There are **12,358** citations and
**7,541** unique source documents.

The [verified Batch 1201 site](release_batch_1201_page444.md) is
unchanged. This checkpoint did not rebuild or deploy a site.

## Resume

Open private `research/backups/batch1203-source-reviews.sqlite` or
replay on a copy of the Batch 1202 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page142-army_batch-1203_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1203_page142_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page330-followup_batch-1203_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page122-mary-donovan_batch-1203_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1203_mary_donovan.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 144 --limit 50
```
