# Batch 1137 — page 227 first-review closure

All **46** printed entries have individual saved first reviews. Page
outcomes: **27** need identity review, **1** needs timing review,
**9** have occupation observations, **8** require archival review,
and **1** has conflicting sources. These are first historical reviews,
not completed protocols or examinations of the personnel files.

- **Army comparisons:** **15** of **18** exact protected fields had
  hits; none of **3** optional padded fields matched. Three
  clearly earlier civilian occupations were accepted with the
  [opening review](research_batch_1137_page227_opening.md). Seven
  later Army observations carry an explicit timing qualification,
  including student status for John B. Jacobsen. The codebook
  categories name no employers. A duplicate-prone Joseph Jackson
  and four name disagreements were withheld. Neither Harold B.
  Jacobsen filing was merged; the other Jacobsen/Jacobson spellings
  were not silently changed. The unrelated service entry returned
  by Junior C. Jackson's exact field is recorded as a conflict,
  not a public occupation.
- **Nestor E. Jacot:** The [Army historical article](https://www.dvidshub.net/news/451316/operation-magpie-liberates-allied-prisoners-china-17-aug-1945)
  independently documents the indexed name and Technician Fifth
  Grade rank. The separate November 1942 Army civilian category is
  secretary. It identifies no workplace and does not establish an
  OSS intake date. The [veterans' account](https://442sd.org/learn/soldier/shigeru-hamada/)
  gives a different rank and did not override the index.
- **Rolf Jacoby:** A [published obituary](https://www.washingtonpost.com/archive/local/1989/05/10/francis-x-dooley-67-dies/be7952e8-3f9b-4a8b-bc55-fe5b3a628a8f/)
  reports that the later U.S. diplomat taught at Goddard College
  before joining the Army in 1941. The Army record corroborates the
  year and music occupation for the same-name candidate, but its
  protected field does not agree with the OSS index. A separate
  [Hamburg record](https://www.stolpersteine-hamburg.de/en.php?BIO_ID=2564&MAIN_ID=7)
  documents a different wartime chronology for another person of
  that name. Goddard remains a held lead, not a published employer.
- **Other held leads:** The [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1945-pt8/pdf/GPO-CRECB-1945-pt8-4.pdf#page=95)
  documents a Hans Jacob's translation and broadcasting, but not a
  bridge to his OSS listing. William Hardin Jackson's printed name
  is retained; the similarly named colonel's two law firms remain
  in review rather than attributed to the index record.

## Coverage

- **23,978/23,978** printed rows linked to **23,933** active entities;
  **716** possible duplicate groups and **634** recorded conflicts.
- **21,337/23,933 (89.1531%)** have saved research attempts; **2,596**
  await first review. **666 (2.7828%)** have verified named employers,
  and **1,535 (6.4137%)** have broader verified evidence.
- **20,048 (83.7672%)** assessed for archival follow-up; **11,412**
  explicitly require it. The database has **10,460** citation records,
  representing **6,175** unique source documents. The public version
  selects **8,616** source entries. See [all status and confidence counts](research_coverage.md).

The private checkpoint is `batch1137-page227-closing.sqlite`. To
replay into a copy of the [page 227 opening database](research_batch_1137_page227_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page227-army_batch-1137_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1137_page227_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page227-closing_batch-1137_2026-11-30.json
```
