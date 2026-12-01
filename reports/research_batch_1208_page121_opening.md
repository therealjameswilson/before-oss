# Batch 1208: page 121 Army comparisons and earlier education

Reviewed **16** individual profiles and made **16** Army candidate decisions:
**5** accepted links and **11** held candidates. Three already reviewed
exact-hit profiles and one previously reviewed no-hit profile were left
untouched. All **46** printed rows and their separate links remain in the
database. **26** profiles on the page still lack a recorded source inspection.
No physical personnel file was inspected.

- **Nicholas R. Doman**: the [University of Colorado alumni record](https://www.colorado.edu/alumni/events/alumni-weekend/awards/previous-award-winners)
  identifies him with the 1935 law class. [Domokos Szokolay’s archival study](https://real-j.mtak.hu/28572/13/szazadok_2025_03_PDFA.pdf#page=136)
  independently names the same initialized person in references to OSS records.
  Colorado is a documented student affiliation, not an employer; the degree
  type, intervening legal work and first OSS date have not been established.
- **Daniel R. Donoskovic**: the [Fields of Honor memorial biography](https://memorial.fieldsofhonor.com/case/31123-donoskovic-daniel-robert)
  reports three years at East Technical High School before his March 1943
  enlistment. The same enlistment day appears in the Army comparison; that
  card does not identify his school or prove attendance. The school finding
  is qualified and his first OSS appointment remains unknown.
- The 1941–1942 Army data supports broad civilian groups for **Franco Donato**
  (retail managers), **Ralph J. Donenfeld** (other managers and officials), and
  **Lonnie L. Donnell Jr.** (drilling across mineral extraction and construction).
  None names a particular employer. The drilling record does not establish
  employment with an oil company and makes no change to Oil Companies.
- The print retains **David C. Donaldosn**; the matching Army field gives
  *Donaldson*. This is a lead for spelling review, not a verified alias or
  proof of schooling. Two matching Army versions for **Wenly Dong** agree
  on date and category but have different underlying records. They are
  retained without assigning the category as a pre-OSS role. The two
  **George J. Donish** and two **John L. Donnelly** originals stay separate.

## Working coverage

| Measure | Count |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,773 / 23,933 |
| Verified named employer | 752 / 23,933 (3.1421%) |
| Verified affiliation or status | 1,841 / 23,933 (7.6923%) |
| Assessed for archival follow-up | 22,835 / 23,933 (95.4122%) |

**1,160** profiles lack a recorded inspection. The new **5** claims comprise
**4 high** and **1 qualified medium**; none asserts a new named employer.
Active totals: **2,113** confirmed, **6,951** high, **4,640** medium,
**535** low, **514** conflicting, **5** unresolved. The working status totals
are **552** verified employer, **440** earlier employer, **3,539** occupation
or status only, **362** completed, **1,150** no reliable result after protocol,
**11,963** archival review, **3,871** identity review, **258** temporal review,
**654** conflicting sources, **2** blocked by source access, **252** candidate
found, **890** in progress, and **0** not started. The database has **717** possible
duplicate groups, **737** conflict flags, **12,417** source citation records over
**7,581** unique source documents, and **36,830** claim-to-source links.

All **853** Python tests, SQLite integrity and foreign-key checks passed.
The website remains on the previous release. The 26 remaining p. 121 cases
are the next review cohort; a logged attempt does not close a case.

## Resume

Use private `research/backups/batch1208-page121-opening.sqlite`, or replay on
a copy of the Batch 1207 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page121-opening_batch-1208_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1208_page121_opening.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 121 --limit 50
```
