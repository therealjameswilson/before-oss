# Batch 1232: Page 131 closeout

This checkpoint adds **26** first documented source inspections,
**24** citation records representing **21** newly counted documents,
**three** cited published findings (one confirmed and two high), and
**one** medium-confidence finding withheld pending identity review.
All **46** printed entries on page 131 have at least one documented
source inspection. No physical personnel file was examined.

- **Isabel M. Eccles:** In her [Naval War College oral history](https://www.usnwcarchives.org/repositories/2/archival_objects/219523),
  she describes working in Brooklyn for the **Sperry Gyroscope Company**
  after taking a bench assembly and inspection course. She left the
  job before the move to Washington and subsequently worked for OSS.
  This establishes earlier paid employment, not a definite immediate
  transfer or a documented payroll title. In the prewar Washington
  section of the same interview she describes her **American Red
  Cross Gray Lady** volunteering. That is recorded separately.
- **Zacharia C. Ebaugh Jr.:** The contemporary [Western Maryland College catalog](https://hoover.mcdaniel.edu/archives/Catalog/cat1942.pdf#page=89)
  and campus publications document student and military cadet status.
  A [U.S. Army historical account](https://arsof-history.org/articles/v4n2_wings_over_burma_page_1.html)
  names him as an OSS captain. College attendance is not a civilian
  job or an Army commission; his first assignment and any paid work
  are still open questions.
- **Albert P. Ebright:** Army and institutional sources trace an
  Albert Peter Ebright who served in the 11th Cavalry. The short field
  and ungraded OSS filing do not independently connect the two
  references. The dated December 1941 cavalry lead is withheld.
- **Other holds:** The two Eckel and two Eckstrom filings remain
  separate. A private field comparison rejected the Otto Eckert
  aircrew candidate. The padded Claude L. Edge lead is dated after
  OSS and supplies no prewar job. All **11** saved newspaper
  pointers for three profiles could not be opened and were not
  counted as inspected. No work was attributed from those pages.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,231 |
| Profiles still lacking a first documented inspection | 702 |
| Inspection gaps on page 131 | 0 |
| Inspection gaps on page 132 | 44 |
| Profiles with verified named employers | 764 |
| Profiles with verified affiliations or status | 1,885 |
| Profiles assessed for archival follow-up | 23,267 |
| Citation records / unique source documents | 12,762 / 7,865 |

All **854** Python tests passed, along with SQLite integrity,
foreign-key, citation presence, chronology flag and protected-field
checks. The [coverage report](research_coverage.md) records the
complete confidence and disposition counts. This checkpoint was not
built for the website or deployed.

Resume with the private Batch 1232 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 132 --limit 46
```
