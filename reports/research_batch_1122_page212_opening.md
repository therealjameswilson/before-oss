# Batch 1122 — page 212 opening checkpoint

Three of the 42 previously unreviewed page 212 profiles have a saved
first review. Page 212 now has **7/46** with a saved attempt.

- **Louise W. Holborn.** The [Wellesley faculty bulletin](https://core.ac.uk/download/pdf/217025401.pdf)
  and [president's report](https://files.core.ac.uk/download/pdf/217002995.pdf)
  establish her history instructorship from 1939 and its end by the
  close of 1941–42. [Jessica Reinisch's archival study](https://eprints.bbk.ac.uk/23692/3/23692.pdf)
  places Holborn in the OSS in 1942 without an exact entry date.
  Neither direct recruitment from Wellesley nor an intervening
  employer is established.
- **Leicester B. Holland.** The [personal papers finding aid](https://www.ascsa.edu.gr/index.php/archives/leicester-b.-holland-papers)
  documents earlier teaching posts at the University of Pennsylvania,
  the American School of Classical Studies at Athens and Vassar.
  The [Library of Congress annual report](https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf)
  dates his last day as chief of the Prints and Photographs Division
  to September 30, 1943. The finding aid documents OSS work in 1944
  but does not establish an exact transfer. The Library affiliation
  is recorded as documented earlier work.
- **Annemarie B. Holborn.** A [1933 review](https://www.dbnl.org/tekst/_gid001193301_01/_gid001193301_01_0088.php)
  documents her work on a selected edition of Erasmus. This is a
  professional credit, not evidence that the publisher employed her.
  Her own named wartime section and separately documented work support
  identification, not the career of another member of the family.

## Coverage and verification

**23,978/23,978** source rows remain linked. **20,667/23,934
(86.3500%)** people have a saved attempt; **3,267** await a first
review. **649 (2.7116%)** have a verified named employer; **1,480
(6.1837%)** have a verified affiliation. **19,405 (81.0771%)**
have been assessed for archival follow-up, not necessarily inspected
in person. The database holds **10,049** citation records across
**5,892** unique source documents. **575** Python tests and a
**200-profile** audit passed. A scratch export changed exactly three
page 212 profiles, preserved the non-employer credit, and found no
unexpected protected identifiers in **69** public assets. The live
site remains on the separate Batch 1121 release.

Resume from the private `batch1122-page212-opening.sqlite` checkpoint,
or replay onto the [page 211 closing checkpoint](research_batch_1121_page211_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page212-opening_batch-1122_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
