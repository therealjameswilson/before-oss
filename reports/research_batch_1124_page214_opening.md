# Batch 1124 — page 214 opening checkpoint

Two of the 46 profiles now have saved first reviews.

- **Claire Holt (p. 214/3).** The [Cornell University Library archival
  biography](https://rare.library.cornell.edu/asian-history-culture/holt/)
  names her employer, *The New York World*, where she reported and
  reviewed dance before traveling to Indonesia in 1930. An [independent
  history](https://www.academia.edu/128057368/American_Visions_of_the_Netherlands_East_Indies_Indonesia)
  corroborates the earlier dance journalism and her OSS research in
  wartime Washington. The newspaper is a documented earlier employer,
  not an established last civilian post. The catalogued association
  with Margaret Mead needs dated corroboration before it can be called a
  predecessor assignment or tied to a named institutional employer.
- **Aldrich F. Homola (p. 214/32).** The [OSS personnel citations](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf)
  corroborate the distinctive name and technical-sergeant grade.
  A protected Army comparison is consistent with that identity, but
  the Army entry is from May 1946. Neither item documents a prior
  civilian job, and the 1946 occupation code was not backdated.

Working coverage: **23,978/23,978** linked rows; **20,753 of
23,934 (86.7093%)** with a saved attempt; **650 (2.7158%)** with a
verified named employer; **1,483 (6.1962%)** with a verified affiliation;
**19,483 (81.4030%)** assessed for archival follow-up. **3,181**
still await a first review. There are **10,091** citation records
across **5,919** documents. First-review coverage is not full source
protocol completion or physical-file inspection.

All **585** Python tests and the **200-profile** audit passed.
The scratch export changed exactly the two intended profiles and
found no unexpected full protected identifiers in **69** public assets.
The site still serves [Batch 1123](release_batch_1123.md).

Resume with the **44** remaining page 214 first reviews from the
private `batch1124-page214-opening.sqlite` checkpoint. To replay
the new evidence over the Batch 1123 closing database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page214-opening_batch-1124_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1124_page214_opening.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
