# Batch 1124 — page 214 first-review closure

All **46** printed page 214 lines now have saved first reviews: two
opening reviews, 14 protected Army comparisons, and 30 subsequent
reviews. Original names and rank context were checked against the
pinned NARA PDF. An attempt is not an exhaustive search or file review.

- **Claire Holt:** Cornell's [archival biography](https://rare.library.cornell.edu/asian-history-culture/holt/)
  documents her work as a reporter and dance reviewer for *The New York
  World* before her 1930 trip to Indonesia. This is an earlier employer,
  not an established immediate or last civilian affiliation.
- **Boleslav A. Holtsman:** The [CIA History Staff draft](https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0004.pdf)
  and its [related institutional article](https://www.cia.gov/readingroom/docs/STUDIES%20IN%20INTELLIGENCE%20NAZI%20-%20RELATED%20ARTICLES_0015.pdf)
  link him to wartime OSS service. The draft dates Army entry to 1942
  and notes Lutheran ordination. It does not identify the last military
  unit before OSS, a congregation or a paid church position.
- **Protected comparisons:** Eleven were accepted and three kept
  provisional. Eight occupational categories and two student
  observations are dated to their Army entries; none gives an employer,
  school or immediate predecessor. One accepted comparison has an
  undefined occupation code. The unnumbered Hillery Holt filing remains
  separate; William Holstein, George Homa and Joe B. Honeycutt require
  corroboration for a suffix or spelling difference.
- **Withheld employer leads:** A [1943 occupational inventory](https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01311/pdfa/01311-00023.pdf)
  records Railway Express work for Kusuo Honda. The [American University
  archives-based account](https://www.american.edu/cas/news/how-au-aided-refugee-scholars-from-nazi-germany.cfm)
  documents earlier railroad employment and a 1939 lectureship offer for
  Ludwig M. Homberger. These describe plausible candidates, but the
  specific OSS filings still need independent linkage. Neither lead is in
  the public employer counts. The 1951 Foreign Service information for
  Vorda M. Honnold is not evidence of earlier work.

## Coverage

- **23,978/23,978** linked source rows; **23,934** active person entities
  and **715** possible duplicate groups.
- **20,797/23,934 (86.8931%)** people have at least one saved attempt;
  **3,137** still await a first review. Page 214 dispositions: one earlier
  named employer, eight occupation-only, two temporal review, 18 identity
  review, and 17 requiring archival review.
- **650 (2.7158%)** people have a verified named employer; **1,484
  (6.2004%)** have a verified affiliation. **19,523 (81.5702%)** have
  been assessed for archival follow-up; **11,295** specifically require
  it. Assessment is not original-file inspection.
- **10,112** citation records across **5,933** unique documents.
  The [coverage ledger](research_coverage.md) gives all status and claim
  confidence counts.

Resume from the private `batch1124-page214-closing.sqlite` checkpoint
with page 215 and the unresolved and archival-review queues. To replay
from the opening checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 214 --row-start 1 --row-end 46 --max-candidates 180 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page214-army_batch-1124_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1124_page214_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page214-closing_batch-1124_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
