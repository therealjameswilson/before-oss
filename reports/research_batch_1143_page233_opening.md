# Batch 1143 — page 233 opening checkpoint

All **46** printed names and grades on page 233 were visually checked.
This checkpoint saves **five** first reviews; **40** on the page still
await a first review, and one other entry has a prior preliminary
attempt. The Army comparison had **15/21** exact field hits and **0/5**
optional padded hits. No durable affiliation is inferred from the
remaining unreviewed comparisons.

- **Larrabee M. Johnson:** The April 1941 event reported in
  [Dartmouth's Binghamton notes](https://archive.dartmouthalumnimagazine.com/article/1941/5/1/binghamton)
  lists Larry Johnson in the Class of 1943. The
  [2015 notes for that class](https://archive.dartmouthalumnimagazine.com/article/2015/1/1/1943)
  give his full distinctive name. The
  [January 1946 class report](https://archive.dartmouthalumnimagazine.com/article/1946/1/1/1943)
  places him with OSS in Burma. The official Army entry independently
  matches the protected field, name and Private grade. The 1941
  college affiliation is student status, not employment, and the
  1943 Army student observation names no school. Fort Benning is
  documented without an OSS transfer date. His later law practice
  is not evidence of an earlier employer.
- **Harry F. Johnson:** The exact Army field, full indexed name and
  Technical Sergeant grade agree. The comparison record is dated
  November 2, 1945, after OSS was dissolved. It cannot establish when
  the civilian work began. No occupation or employer was published.
- **Major George M. Johnson:** No optional padded match was found.
  A same-name second lieutenant and a differently ranked Junior do
  not establish the indexed identity. The original commission and
  protected field are needed to disambiguate.
- **Gerald A. Johnson** and **Howard E. Johnson:** The exact Army
  field for Gerald names James B. Scofield. Howard's field is shared
  with Elmer C. Jensen on printed page 230, and the Army record
  carries the Jensen name. The index entries and original spellings
  remain separate; neither Army occupation was transferred.

The unpublished working database has **21,523/23,933 (89.9302%)**
with saved research attempts, **669** verified named employers,
**1,552** people with broader verified affiliations, and **20,260**
assessed for archival review. **2,410** await a first review across
the remaining index. The working checkpoint adds **one** high-confidence
student affiliation claim and **seven** supporting or contextual links.

Resume from the private `batch1143-page233-opening.sqlite` checkpoint,
or replay the opening bundle and Army review decisions into a copy
of the [page 232 closing checkpoint](research_batch_1142_page232_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page233-opening_batch-1143_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1143_page233_opening.csv
```
