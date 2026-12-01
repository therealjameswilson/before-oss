# Batch 1251: Page 141 opening

This checkpoint adds **22** documented first source inspections,
**13** cited findings (**9 high**, **4 medium**), and **13** reviewed
Army candidates. Of **46** profiles on page 141, **23** have a
documented first inspection, including the previously reviewed
Linn M. Farish filing. **23** still need a first inspection.

- **Creekmore West Fath:** The [Texas Tech finding
  aid](https://www.depts.ttu.edu/swco/guide/f.php) and the [University
  of Texas chronology](https://endowments.giving.utexas.edu/creekmore-and-adele-hay-fath-endowments/)
  distinguish his legal education from the Austin law practice he
  opened with Bob Eckhardt in 1939. The chronology identifies later
  House, presidential commission, Senate, and Board of Economic
  Warfare legal posts. The [Senate records
  guide](https://www.archives.gov/legislative/guide/senate/chapter-13.html)
  independently identifies Fath as committee counsel. University of
  Texas sources place his OSS assignment within U.S. Army service;
  neither an exact transfer day nor a prior Army subunit is asserted.
  The Board is the last documented civilian agency in the sequence,
  but it was [abolished July 15, 1943](https://www.archives.gov/research/guide-fed-records/groups/169.html),
  five days before the matching literal Army-card date. There is no
  record of an appointment with its successor or of his exact last
  day as a civilian. The verified-employer statistic includes this
  documented private practice as self-employment, not a named law firm.
- **Maurice Fatio:** The [architectural finding
  aid](https://preservationfoundationofpalmbeach.libraryhost.com/agents/people/15)
  documents the architect’s early work and partnership, but does not
  identify the unnumbered OSS filing. No employer was assigned.
- **Army comparators:** Five dated occupation or student categories
  were recorded without a named employer or school. Two exact-field
  hits name different people; another omits the printed middle
  initial. Four common-name hits were retained as plausible candidates
  rather than published as work. Saved press leads were not counted
  as inspected. No original A1-224 personnel dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,652 / 23,933 |
| First-inspection gaps overall / page 141 | 281 / 23 |
| Profiles with verified employment, including self-employment | 776 |
| Profiles with verified affiliation or status | 1,930 |
| Profiles assessed for archival follow-up | 23,669 |
| Citation records / unique source documents | 13,030 / 8,068 |

All **860** Python tests passed. Both imports replayed without
duplicating the 22 attempts, 13 findings or 13 candidate decisions.
SQLite, claim-level citation and redaction checks passed. The
[coverage report](research_coverage.md) lists the exact confidence
and status totals. The public site was not rebuilt or redeployed.

With the private Batch 1251 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 141 --limit 46
```
