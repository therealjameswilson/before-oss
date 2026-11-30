# Batch 1137 — page 227 opening checkpoint

Four of the **46** printed entries now have first reviews. This is
working data; it has not been published.

- **Howard A Jackson:** April 28, 1942 Army entry, civilian category 316,
  general farm hand. No specific farm or employer is identified.
- **James O Jackson:** April 21, 1942 Army entry, civilian category 175,
  salesperson. No employer or product is identified.
- **Leonard Jacobs:** February 9, 1942 Army entry, civilian category 170,
  sales clerk. No employer or product is identified.
- **William Hardin Jackson:** The [Georgetown papers](https://findingaids.library.georgetown.edu/repositories/15/archival_objects/1264642)
  and [Army history](https://www.govinfo.gov/content/pkg/GOVPUB-D114-PURL-gpo183492/pdf/GOVPUB-D114-PURL-gpo183492.pdf#page=48)
  identify a William Harding Jackson who was a wartime Army colonel.
  The Army caption places him with Donovan but does not establish his
  formal OSS appointment. The indexed middle name ends in `Hardin`.
  The connection is plausible, but the file identification has not
  been verified. [The legal career described for the candidate](https://doi.org/10.2307/jj.27300007.10)
  remains a lead, not an employer claim for this profile. The adjacent
  William C Jackson entry is separate.

The three occupational observations are based on privately matched
nonshared fields, name elements and the period [codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).
The dates precede OSS's creation; they are observation dates, not
employment start dates. A page-wide comparison found **15** hits for
**18** exact fields and none for **3** optional padded fields. Only
the three reviewed matches above were accepted in this checkpoint.

The working database has **21,295/23,933 (88.9776%)** with saved attempts,
**1,535 (6.4137%)** with a verified occupation or affiliation, **666
(2.7828%)** with a verified named employer, and **20,012 (83.6168%)**
assessed for archival follow-up. **2,638** still await first review,
including **42** on page 227. SQLite integrity, foreign-key and
**200-profile** checks passed.

Resume with private `batch1137-page227-opening.sqlite`, or replay the
following into a copy of the Batch 1136 closing database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page227-opening_batch-1137_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1137_page227_opening.csv
```
