# Batch 1120 — page 210 first-review closure

All **46** printed lines on page 210, including the separately
filed Box 355 entry, have saved individual first reviews. This
release adds **46** reviews to the published Batch 1119 snapshot:
the two opening reviews, 13 evidence-checkpoint reviews, then
Hodet and the 30 remaining first reviews in this closing pass.

- **Thomas Richard Hodet.** The [1950 State Department register](https://archive.org/download/biographicregist1950unit/biographicregist1950unit.pdf#page=255),
  printed p. 237, documents procurement at an unnamed U.S. submarine
  base (1934–39), procurement and property custody at the Department
  of the Interior (1939–40), and publications work at the Bureau of
  the Census (1940–41). Its retrospective intelligence entry begins
  in 1941, before [formal OSS establishment in June 1942](https://www.archives.gov/research/guide-fed-records/groups/226.html).
  The edition does not itself establish the predecessor agency or
  exact transfer chronology. The Census post is therefore recorded
  as earlier civilian work, not as a verified immediate predecessor.
- **George H. Hobson and Victor F. Hockmeyer.** The
  [OSS field board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=60)
  establishes Hobson's United States Television Manufacturing
  Corporation work without assigning an immediate or last job.
  [Lowell's industrial history](https://lowelllandtrust.org/wp-content/uploads/2016/11/Changing_Course_A_History_of_River_Meadow_Brook_Final.pdf)
  places Hockmeyer at Hockmeyer Brothers by the 1936 mill purchase;
  a later directory does not push his presidency back to that date.
- **Prior study is not employment.** Two University of Detroit
  campus issues document Gerard J. Hodkinson's student status.
  A later-than-May 1943 Army record supports a qualified student
  observation for Carl L. Hobson but names no school.
- **Holds stay visible.** The 30 closing holds include 19 requiring
  identity review and 11 requiring archival review. The 13 profiles
  with exact-name Army leads had no protected-name bridge; 9,200,232
  records were scanned and revalidated. Wartime namesake leads
  are not assigned. A 1941 sports report about a Victor Hodge in
  *Aruba Esso News* is not evidence of work for an oil company.
  Both Hofer filings remain separate from each other and from an
  unverified career attribution.

## Coverage

- **23,978/23,978** linked source rows; **23,934** active person
  entities and **715** possible duplicate groups. Commissioned
  classification: **2,540 yes**, **7,757 no**, **13,637 unknown**.
- **20,618/23,934 (86.1452%)** with a saved research attempt;
  **3,316** without a first review. First review is not completion
  of every source and archive follow-up.
- **647 (2.7033%)** with a verified named employer; **1,474 (6.1586%)**
  with a verified affiliation. **19,362 (80.8975%)** assessed for
  archival follow-up; **11,229** are specifically marked as requiring
  archival review. Assessment is not original-file inspection.
- **10,004** source citation records across **5,860** unique documents.
  These are not the number of claim-to-source links. The
  [coverage ledger](research_coverage.md) gives the exact stored
  claim-confidence and research-status breakdown.

Continue on page 211 and the existing identity and archive follow-up
queues. The private checkpoint is `batch1120-page210-closing.sqlite`.
To replay these closing additions from the
[evidence checkpoint](research_batch_1120_page210_evidence.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-thomas-hodet_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-closing_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
