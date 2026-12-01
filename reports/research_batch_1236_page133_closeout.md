# Batch 1236: Page 133 closeout

This checkpoint adds **25** first source inspections, **12** citation
records (**10** newly counted distinct documents), two cited historical
findings and one withheld employer lead. Every one of the **46** printed
entries, linked to **45** distinct profiles on page 133, now has a first
documented source inspection. This is not a declaration that all their
employers are known or that all original dossiers have been inspected.

- **André-Georges Eichart:** [Suzanne Bertillon’s June 1945 report](https://www.cia.gov/readingroom/docs/REVIEW%20OF%200SS%20CHAIN%201942_0001.pdf#page=84)
  states that he had held a lieutenant’s reserve commission for about
  ten years and identifies him as a dentist by profession. The
  [French Defense Historical Service register](https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_E.pdf#page=18)
  corroborates his full name and birth details. The dental role is a
  qualified occupation; no named employer, practice dates, or immediate
  transfer is asserted.
- **George H. Eicholtz:** A [dated career account](https://www.penwellgabeltopeka.com/obituaries/george-eicholtz)
  reports the architect’s 1937–1940 Celotex employment and subsequent
  Army service. The exact name is promising, but neither this account
  nor the related institutional finding aid gives a dated match to
  the OSS major. The employer claim is withheld from publication.
- **Charles Albert Elazar:** [NARA Entry 220](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-220.html)
  identifies award material, not earlier employment. The 1916 Gazette
  text contains his exact name and a separately extracted postal job;
  the original image was inaccessible and column alignment was
  unverified. No occupation was assigned from that lead.
- **Other open cases:** Four exact and four padded field comparisons
  returned no result; this does not disprove service. All seven saved
  newspaper page requests were inaccessible and were not counted as
  inspected. The archival follow-up specifies what to look for and does
  not publish a namesake’s job.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,318 |
| Profiles still lacking a first inspection | 615 |
| Inspection gaps on page 133 / next page 134 | 0 / 45 |
| Profiles with verified named employers | 765 |
| Profiles with verified affiliations or status | 1,898 |
| Profiles assessed for archival follow-up | 23,349 |
| Citation records / unique source documents | 12,829 / 7,921 |

All **854** Python tests passed. SQLite integrity, foreign keys, the
distinct counts of originals and profiles, citations, chronology
flags and protected-field masking also passed. Full dispositions and
claim confidence are in the [coverage report](research_coverage.md).
This checkpoint was not built for the website or deployed.

Resume with the private Batch 1236 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 134 --limit 46
```
