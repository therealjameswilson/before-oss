# Batch 1140 — page 230 first-review closure

All **46** printed entries have saved first reviews and are new since
the prior public release: **34** need identity review, **2** need
timing review, **4** have occupation-only findings, **5** require
archival review, and **1** is a recorded conflict. A first review
is not a completed research protocol or a review of the physical file.

- **Major Albert H. Jenkins:** An [NPS history](https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm)
  states he was recalled to active duty as a Marine reserve captain
  before his June 1942 OSS recruitment. The reserve service is
  presented as the likely immediate military predecessor. The
  exact recall and transfer dates, duty station, and last civilian
  employer are not established. The documented branch corrects
  the earlier automatic Army classification without altering the
  printed `Major` grade.
- **Army comparisons:** **13/17** exact fields produced hits and
  **0/5** optional padded comparisons did. The opening checkpoint
  accepted two date observations. The closing review added three
  qualified observations: Charles J. Jellison, Henning N. Jensen
  and Woodrow W. Jensen. An exact-name audit counted distinct
  eight-character fields for the complete uppercase name in the
  pinned Army file. Seven name-collision cases remain provisional
  pending another identifier, and one printed field shared by
  Elmer C. Jensen and Howard E. Johnson is explicitly conflicting.
  No raw identifiers or unverified occupations are published.
- **Held documentary leads:** Clyde Jennings Jr.'s obituary describes
  wartime intelligence service but does not confirm the indexed
  first lieutenant or a dated earlier employer. Robert Jennings's
  naval-grade entry and Lieutenant Anton Jensen's Danish-marked entry
  both require their own original appointment records. The two
  William Jennings entries remain separate, and the printed
  spellings `Jenings` and `Dorothyy` remain recoverable.

## Coverage

- **23,978/23,978** printed rows linked to **23,933** active index
  entities; **716** possible duplicate groups and **637** recorded conflicts.
- **21,472/23,933 (89.7171%)** with saved attempts; **2,461** await
  first review. **668 (2.7911%)** with verified named employers,
  and **1,544 (6.4513%)** with broader verified evidence.
- **20,175 (84.2978%)** assessed for archival follow-up; **11,437**
  explicitly require it. **10,515** citation records represent
  **6,208** unique documents. The public release selects **8,648**
  source entries. See [all status and confidence counts](research_coverage.md).

Private checkpoint: `batch1140-page230-closing.sqlite`. Replay into
a copy of the [page 230 opening database](research_batch_1140_page230_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page230-review_batch-1140_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1140_page230_review.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page230-closing_batch-1140_2026-11-30.json
```
