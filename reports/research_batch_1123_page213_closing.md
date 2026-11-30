# Batch 1123 — page 213 first-review closure

All **46** printed lines have saved first reviews. One was already
reviewed; this batch adds **11** protected comparisons and **34**
discovery outcomes. The original spelling and rank columns were
checked against the pinned National Archives PDF. First-review
coverage does not mean everyone's earlier work has been identified.

- **Army comparisons.** Of 11 candidates, seven nonshared exact-name
  comparisons were accepted. Six support dated civilian code
  observations; the seventh has an undefined code. Two first-name
  differences remain conflicting and one unrelated record was
  rejected. Norbert A. Holloran's comparison remains probable
  because a separate Halloran filing on p. 189 shares the protected
  field. No merge or transfer of the code was approved.
- **Pauline C. Hollingsworth.** The two Box 343 filings remain
  separate. The presentation-object catalogue is a discovery lead,
  not a verified transcription, job record or basis for merging.
- **Urban T. Holmes.** The [1940–41 UNC catalogue](https://upload.wikimedia.org/wikipedia/commons/a/ad/University_of_North_Carolina_catalogue_%28serial%29_%28IA_universityofnort19401941%29.pdf)
  directly documents Urban Tigner Holmes Jr.'s professorship.
  The [trustees' volume](https://dev.fromthepage.com/unclibraries/unc-system-board-of-trustees/40002-sv0002)
  provides a locator for a wartime leave lead. The decisive leaf
  must be independently inspected before accepting the exact
  transition. The appointment candidate remains private.

## Coverage

- **23,978/23,978** source rows linked; **23,934** active entities
  and **715** possible duplicate groups.
- **20,751 (86.7009%)** have a saved attempt; **3,183** await a
  first review. The page's outcomes include one previously verified
  employer, six occupation-only observations, 19 identity-review
  cases and 20 requiring archival review.
- **649 (2.7116%)** have a verified named employer; **1,482
  (6.1920%)** have a verified affiliation. **19,481 (81.3947%)**
  have been assessed for archival follow-up; **11,278** specifically
  require it. Original-file inspection is not implied.
- **10,086** citation records across **5,916** unique documents.
  The [coverage ledger](research_coverage.md) contains the exact
  saved confidence and research-status breakdown.

Resume with page 214 and the identity and original-file queues.
The private checkpoint is `batch1123-page213-closing.sqlite`.
To replay from Batch 1122, stage the official Army comparators if
absent and import the reviews:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 213 --row-start 1 --row-end 46 --max-candidates 180 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page213-army_batch-1123_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1123_page213.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page213-closing_batch-1123_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
