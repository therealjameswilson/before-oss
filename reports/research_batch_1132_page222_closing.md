# Batch 1132 — page 222 first-review closure

All **46** printed rows now have saved individual outcomes. There
were **44** first reviews since the opening checkpoint and **45**
since the last published batch; Frank V. Huston was already
reviewed. The page has **1** completed case, **1** additional
documented employer, **6** occupation-only cases, **3** temporal
questions, **27** cases needing identity review, **7** requiring
archival review and **1** recorded identity conflict. No physical
file was pulled. A first review is not a completed research protocol.

- **Nolen L. Hussey:** The [1940 business entry](https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1940-part-29.htm)
  and [1942 personal entry](https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1942-part-139.htm)
  identify Hussey as an insurance representative for Boit, Dalton &
  Church. Neither directory establishes continuous employment, when
  the job ended, or that it was the last civilian employment before OSS.
- **Huus:** The printed name is Wils Huus. Both the Army record and the
  roster reproduced in [Matthew T. Bolland's book](https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/)
  name Nels Huus and independently match the protected field. The
  [Denver Public Library roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf)
  places Nels Huus in the 99th Infantry Battalion headquarters. The
  profile retains the printed name, shows the likely linkage and
  documents the unit without asserting a formal alias or exact transfer.
- **Army observations:** Six dated categories name no employers.
  Herbert S. Hurr's rendered codebook page distinguishes the semiskilled
  aircraft-construction code from the preceding automobile code.
  Enoth G. Hutchins's surviving Army entry postdates OSS and is not
  used to infer earlier work. William C. Hurley's protected field
  matches a different name; neither occupation nor service is transferred.
  Of four short fields checked with leading-zero normalization, two
  matched the exact indexed names. Neither linked a named earlier job.
- **Open leads:** The 1944 federal register lists a Henry F. Hurley at
  the War Production Board; it does not itself match the 1942 Army
  filing or place the appointment before OSS. A [wartime Hoover
  memorandum](https://digitalcollections.hoover.org/internal/media/dispatcher/320783/full)
  records Philip S. Huston's OSS communications role, not his
  predecessor. The Frank U. and Frank V. Huston entries remain distinct.
- The [opening checkpoint](research_batch_1132_page222_opening.md)
  documents Jacob Coleman Hurewitz's graduate study and Army entry
  separately. Neither is classified as civilian employment.

## Coverage

- **23,978/23,978** rows linked; **23,933** active entities; **716**
  possible duplicate groups; **632** recorded conflicts.
- **21,112 (88.2129%)** have a saved attempt; **2,821** await a first attempt.
- **665 (2.7786%)** have a verified named employer; **1,513 (6.3218%)**
  have a verified affiliation. Named-employer claim counts:
  **90** confirmed, **856** high, **309** medium, **4** low and **2** conflicting.
- **19,838 (82.8897%)** assessed for archival follow-up; **11,371**
  specifically require it. **10,347** citations across **6,100**
  unique documents. Full status and claim counts are in the
  [coverage report](research_coverage.md).

Resume from the private `batch1132-page222-closing.sqlite` checkpoint,
or replay into a copy of the page 222 opening database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page222-army_batch-1132_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1132_page222_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page222-closing_batch-1132_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
