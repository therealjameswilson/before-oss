# Batch 1121 — page 211 first-review closure

All **46** printed rows on page 211 have separate saved first reviews.
The closing pass adds **24** to the preceding 22-person checkpoint.

- **Robert J. Hoff.** A [wartime OSS board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=14)
  (Hoover Institution Library & Archives, HIA-GOODFELLOW-4-A-9-9-9,
  image 14, paragraph XLIX) links the officer to the Box 339 filing.
  It describes earlier civilian work as a transportation officer for
  an unnamed bus company and gives April 1941 as his Army entry.
  The two findings are recorded separately. Neither the company's
  name nor the exact transition into OSS is established.
- **Paul R. Hoffmaster.** A [1999 obituary](https://www.washingtonpost.com/archive/local/1999/03/27/paul-r-hoffmaster-art-instructor-dies/0a1f1c7c-139d-4fd6-9f84-943822b0c94d/)
  documents a Paul Richard Hoffmaster's illustration work for the
  Kaufman Advertising Agency and subsequent wartime Army service.
  Two Army name comparators exist, and the illustrator is not
  independently linked to the Box 340 filing. The candidate is
  recorded for private review, not public employer analytics.
- **Other unresolved cases.** The two Elaine V. Hogeland filings
  remain distinct in Boxes 340 and 355. Joseph P. Hoguet Jr.'s
  enlisted name comparator is not linked to his indexed officer
  record; a 1947 directorship is not backdated. Of the 24 closing
  outcomes, 10 are archival-review referrals, 13 require identity
  review, and one establishes an occupation without a named employer.

## Coverage

- **23,978/23,978** linked source rows; **23,934** active person
  entities and **715** possible duplicate groups.
- **20,664/23,934 (86.3374%)** with a saved research attempt;
  **3,270** await a first review. A first review is not full-protocol
  completion or physical-file inspection.
- **647 (2.7033%)** with a verified named employer; **1,477 (6.1711%)**
  with a verified affiliation. **19,402 (81.0646%)** assessed for
  archival follow-up; **11,243** specifically require archival review.
- **10,039** citation records across **5,883** unique source documents.
  See the [coverage ledger](research_coverage.md) for claim-confidence
  and research-status totals across the database.

Continue with page 212 and the existing identity and archival queues.
The private checkpoint is `batch1121-page211-closing.sqlite`.
To replay the closing addition from the
[prior page 211 checkpoint](research_batch_1121_page211_evidence.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page211-closing_batch-1121_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
