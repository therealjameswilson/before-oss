# Batch 1145 — page 235 opening checkpoint

Visual comparison of the printed names and grades located **46** rows
on page 235, representing **46** person entities. This checkpoint saves
**five** first documentary reviews; **41** still await a first review
on this page. The bounded [Army bulk record](https://catalog.archives.gov/id/1263923)
comparison returned **11 of 14** exact printed-row hits and **zero
of five** optional padded hits. Five exact name and field matches were
accepted after review, not all 11 hits. The date for each observation
is the Army record's entry date, not a job or enrollment start date.

| Indexed name | Army entry date | Recorded category | Confidence and limit |
| --- | --- | --- | --- |
| Morton C. Joldersma | June 3, 1943 | Student | Medium; no school or enrollment dates |
| Albert E. Jolis | April 13, 1943 | Manager or official, not elsewhere classified | Medium; no employer or office |
| George C. Jolliffe | May 5, 1942 | Longshoreman or stevedore | High; no employer or port |
| Alfred J. Jonas | January 20, 1942 | Salesperson | High; no employer or industry |
| Ellwyn C. Jones | November 21, 1942 | Machine-shop and related work, not elsewhere classified | Medium; no shop or specific role |

For the three medium observations, the sequence relative to OSS entry
is not established. A [San Diego historical report](https://sandiego.cfwebtools.com/images/files/REVISED%20Historic%20Nomination%20Report%20-%202354%20Plum%20St%20-%20LOW%20Res%20w%20Cover.pdf)
quotes Joldersma's oral history and documents two full-name variants,
but establishes no school. [Edward Jay Epstein's chapter](https://www.2facetruth.com/diamond-invention/chap19.htm)
identifies Jolis as an OSS veteran, but the named Diamond Distributors
work is postwar. The [Maryland National Guard index](https://msa.maryland.gov/msa/stagser/s1400/s1499/html/ssi1499j.html)
entry for George Thomas Jolliffe does not establish a link to George C.
Jolliffe. No immediate affiliation or last civilian employer is added.

The five observations have **23** direct or contextual source links.
Across the index, the working database links **23,978 of 23,978** source
rows and records **21,612 of 23,933** people with a saved attempt
(**90.3021%**). There are **669** with verified named employers,
**1,555** with broader verified affiliation evidence and **20,347**
assessed for archival follow-up. **2,321** people await a first review;
**11,458** are in `requires_archival_review` status. These are not
counts of files personally inspected. SQLite integrity and foreign-key
checks passed. Replaying the batch left attempt, claim, citation-link
and review-decision counts unchanged. These figures are not yet public.

Resume with the private `batch1145-page235-opening.sqlite` checkpoint,
or replay into a copy of the [page 234 closing checkpoint](research_batch_1144_page234_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page235-opening_batch-1145_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1145_page235_opening.csv
```
