# Batch 1126 — page 216 opening checkpoint

Three of the 46 printed entries now have a saved first review.

- **Frederic G. Hoppin (p. 216/2):** A [July 1944 OSS memorandum](https://www.elia.org.gr/userfiles/pdf_archieve/1944%2012-3144%20OSS%2C%20Caiques%2C%20Irini%2C%20Reese%2C%20ISLD%2C%20%5B39%20pgs%5D%20226-210-WN10543%20%28Admin%29.pdf)
  and [March 1946 trade notice](https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19460321_section2.pdf)
  agree on name and Army rank. The trade notice says he resumed the
  Hoppin Bros. & Co. partnership after discharge; the [1940 directory](https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/final-1940-edition-598433/content/fulltext/rmbd_1940final_11_investmentbankersassociationofamerica)
  identifies the firm, not his tenure. The earlier association is
  qualified; it is not a verified last civilian or immediate role.
- **Eri W. Hopseker (p. 216/3):** An accepted protected Army
  comparison supports a skilled-machinist observation in November
  1942, not the name of a company or a precise pre-OSS chronology.
- **Michel G. Horneffer (p. 216/20):** The [theater interview index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full)
  corroborates the full name and adds an interview locator, second
  lieutenant grade and Algiers posting. The later interview index
  does not establish earlier work. Seek interview p. 9, section XXXII.

The local checkpoint contains **23,978/23,978** linked rows and
**20,844/23,934 (87.0895%)** people with a saved attempt.
**652 (2.7242%)** have a verified named employer, **1,486 (6.2087%)**
have a verified affiliation, and **19,560 (81.7247%)** have been
assessed for archival follow-up. **3,090** people still await a
first review, including **43** on page 216.

Database integrity and foreign-key checks and the 200-profile
audit passed. The scratch export confirmed exactly three updated
profiles, no immediate or last-civilian claim, and no unexpected full
protected identifiers across 69 assets. This checkpoint is local.

Resume from `batch1126-page216-opening.sqlite`. The other protected
comparators on page 216 remain unreviewed. To replay against the
Batch 1125 closing database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 216 --row-start 1 --row-end 46 --max-candidates 180 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page216-opening_batch-1126_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1126_page216_opening.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
