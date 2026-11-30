# Batch 1144 — page 234 opening checkpoint

The names and grades of all **46** printed rows were visually checked.
Those rows represent **45** person entities. The two Robert H. Johnson
rows retain their distinct source locations and original grades; they
share the exact indexed name and protected field. This checkpoint
adds **seven** first reviews. **37** people on the page await a first
review, and the separate Ruby I. Johnson profile has preliminary attempts.

- **Glen I. Johnston:** The exact nonshared field and the only full
  matching name in the Army data support a December 1941 general
  office clerk category. The source does not name the employer,
  date the job's start, or establish that this was his immediate
  role before joining OSS.
- **Quentin C. Johnson:** The exact nonshared field and unique full
  Army name support a student observation dated November 1942.
  It names no school. The chronology relative to his OSS intake
  is not established, so the observation is qualified.
- **Robert H. Johnson:** Both original source rows remain visible;
  the first prints Private, the second is ungraded. No exact Army
  match or independently documented earlier role was established.
- **Robert D. Johnson** and **William Johnson:** Neither exact
  Army field carried the indexed name. The William Johnson field is
  shared with two older index entries; those records remain separate.
  No occupation was transferred.
- **Owen D. Johnson** and **Graham Johnston:** The Army candidates
  are retained without published civilian roles. Owen's grade and
  commissioning path need another source; the Graham candidate adds
  a middle initial and suffix not in the index.

The bounded comparison returned **16/21** exact printed-row hits and
**0/2** optional padded hits. The rest are not considered accepted.
The [Army bulk record](https://catalog.archives.gov/id/1263923) and
period code list are joined with the printed index; original
comparison fields are not exported.

The unpublished working database has **21,570/23,933 (90.1266%)**
with saved research attempts, **669** verified named employers,
**1,553** people with verified affiliation evidence and **20,305**
assessed for archival review. **2,363** await a first review across
the index. The checkpoint adds **two** claims, one high and one
medium, supported by **eight** direct or contextual source links.

The private `batch1144-page234-opening-exports` directory contains
the refreshed `nara_pull_list.csv` (**23,454 source-row requests**),
the **23,933-person** review queue and **37,058** attempt rows. Those
exports are generated from this checkpoint and are not committed or
served publicly.

Resume from the private `batch1144-page234-opening.sqlite`, or
replay into a copy of the [page 233 closing checkpoint](research_batch_1143_page233_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page234-opening_batch-1144_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1144_page234_opening.csv
```
