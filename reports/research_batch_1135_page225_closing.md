# Batch 1135 — page 225 first-review closure

All **46** printed entries have saved individual outcomes, all new
since the prior release. **24** need identity review, **6** need
timing review, **5** have occupation observations, and **11** need
archival review. No new named employer or physical file review is
claimed. These are first reviews, not completed protocols.

- **Irving Isaacson:** The [Maine Senate](https://legislature.maine.gov/uploads/visual_edit/s-20180413.pdf)
  and [Harvard Law School](https://hls.harvard.edu/today/cold/) support
  his Army-to-OSS pathway. Earlier law practice is documented, but
  the later law firm is not projected back. See the
  [opening checkpoint](research_batch_1135_page225_opening.md).
- **Leonard Iron Moccasin:** The [National Park Service](https://www.nps.gov/articles/instructing-for-dangerous-missions.htm)
  records a wartime acquaintance's undated recollection of his
  high-school teaching. The 1942 Army entry supplies a separate
  electrician category. Neither names an employer or establishes
  which work came last. The matched Army form contains an extra
  surname letter; the index spelling remains unchanged. The
  [CIA-hosted study](https://www.cia.gov/resources/csi/static/Louis-Ojibway.pdf)
  is by the same historian and is not counted as independent
  reporting of the teaching.
- **Barbara Iselin:** [Foxcroft's own roster](https://www.foxcroft.org/giving/endowment-funds/honormemorial)
  corroborates her class of 1939. [Her obituary](https://obituaries.salemnews.com/obituary/barbara-iselin-sears-1086017208)
  dates graduation and places Sarah Lawrence attendance before OSS
  staff work. Neither school is counted as an employer; the last
  date at Sarah Lawrence and the immediate predecessor are unknown.
- **Army comparisons:** **12** of **13** eight-digit fields had
  hits; none of **7** optional comparison-only padded fields
  matched. Five official occupational observations and one
  teaching recollection are shown with separate dating assessments
  and no employer. A 1946 record and uncertain surname or initial
  matches do not yield pre-OSS claims.
- **Open leads:** A [Thai institutional history](https://pridi.or.th/th/content/2025/07/2548)
  identifies a Free Thai officer with an OSS relationship, but
  not the relation between the two Ayus index spellings or an
  earlier school/employer. The two Ayus and two George Isaac
  entries stay separate. Newton T. Ishiura's same-name 1942 temple
  role and Ayako Ishigaki's literary and federal work also remain
  leads until better linked to the time and identity of each file.

## Coverage

- **23,978/23,978** index rows linked to **23,933** active entities.
  **716** possible duplicate groups and **633** recorded conflicts.
- **21,247/23,933 (88.7770%)** have a saved attempt. **2,686** await
  a first attempt. **665 (2.7786%)** people have verified named
  employers. The broader evidence measure, including occupation,
  covers **1,527 (6.3803%)**.
- **19,965 (83.4204%)** assessed for archival follow-up; **11,398**
  specifically require it. **10,403** citations across **6,135**
  unique documents. See the [full status and confidence totals](research_coverage.md).

Resume from private `batch1135-page225-closing.sqlite`, or replay
into a copy of the page-225 opening checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page225-army_batch-1135_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1135_page225_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page225-closing_batch-1135_2026-11-30.json
```
