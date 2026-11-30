# Batch 1142 — page 232 first reviews

All **46** printed entries in Boxes 374–376 have a saved first
research outcome. Those outcomes record the evidence found and what
would resolve the remaining cases; they are not a claim that 46
personnel folders were examined.

- **Edgar N. Johnson:** The [University of Chicago finding aid](https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.ENJOHNSON)
  and the [published biographical sketch](https://api.pageplace.de/preview/DT0400.9783110651058_A39774397/preview-9783110651058_A39774397.pdf#page=19)
  document his February 1943 release from the University of Nebraska
  to work for OSS. Earlier Wisconsin and Culver teaching posts are
  published separately. Wartime leave is not treated as resignation.
- **Ellsworth Johnson:** The [Army account](https://www.army.mil/article/269664/100_year_old_wwii_veteran_receives_special_forces_honor)
  identifies him as an Army medic when he volunteered for OSS. The
  linked Army entry also gives an unnamed civilian laboratory
  technician or assistant category. Neither identifies the civilian
  laboratory or its dates of employment.
- **Eules M. Johnson** and **Erwin K. Johnson** have dated Army-entry
  observations for nursery or landscaping labor and student status,
  respectively. No employer or school is identified. The separate
  Eules Johnson record in Box 375 is not merged with the Box 376
  record or assigned its occupation.
- The Army comparison found **13/18** exact field hits and **2/5**
  optional padded leads. Three exact-field links were accepted after
  review (including Ellsworth Johnson); ten were retained as probable
  rather than promoted. Both padded matches remain unverified. The
  optional restored-prefix check for the six-character Ernest E.
  Johnson field returned no eligible name match. The code for Charles
  R. Johnson Jr. was not published without corroboration. The VA
  memorial for an Elmer G. Johnson records an Army staff sergeant;
  it does not establish that he is the indexed lieutenant.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Indexed rows linked to public entities | 23,978 of 23,978 |
| Active person entities | 23,933 |
| Entities with a saved non-planned research attempt | 21,518 (89.9093%) |
| Entities awaiting a first research attempt | 2,415 |
| Entities with a confirmed or high-confidence named employer | 669 (2.7953%) |
| Entities with broader confirmed or high-confidence affiliation evidence | 1,551 (6.4806%) |
| Entities assessed for archival review | 20,255 (84.6321%) |
| Entities in requires-archival-review status | 11,450 |
| Possible duplicate groups / entities with conflicts | 716 / 640 |
| Citation entries / unique source documents | 10,555 / 6,229 |

The three evidence bundles add **7** claims of all types (**5 high**,
**2 medium**) and **26** claim-to-source links. The database has
2,099 confirmed, 6,433 high, 4,067 medium, 531 low, 509 conflicting
and 5 unresolved claims of all types; these are not employer counts.
The 200-profile stratified automated consistency audit passed.

## Resume

The private checkpoint is `batch1142-page232-closing.sqlite`.
To replay into a copy of the [opening checkpoint](research_batch_1142_page232_opening.md),
ensure the official Army comparisons for page 232 are present, then run:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page232-army_batch-1142_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1142_page232_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page232-closing_batch-1142_2026-11-30.json
```

The first-review queue continues on printed page 233. Cases needing
original folders or independent corroboration remain open.
