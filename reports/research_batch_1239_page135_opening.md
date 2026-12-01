# Batch 1239: Page 135 opening

This checkpoint adds **18** first source inspections and **13** citation
records (**nine** newly counted distinct documents). There are **11**
cited findings: six high-confidence, four qualified medium-confidence,
and one medium-confidence candidate withheld. **13** exact-field
decisions were imported, five rejected, four retained as plausible,
and four accepted. No original personnel dossier was examined.

- **Gerald Frank Else:** The [Rutgers Database of Classical Scholars](https://dbcs.rutgers.edu/all-scholars/8678-else-gerald-frank)
  records earlier Harvard teaching and Cambridge Junior College
  employment, and identifies Harvard’s Winthrop House senior
  tutorship through 1942 as his last documented civilian role.
  It does not establish a direct Harvard-to-OSS transfer or the
  first Marine assignment.
- **Kamber Elmas:** The [May 1944 board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=64)
  names him as a Brooklyn restaurateur in civilian life. It does
  not name the restaurant, establish ownership, or date the work.
  The broader 1943 Army retail-management category remains a
  separate qualified observation, not a second named employer.
- **Ralph N. Elsmo:** [Bolland’s battalion history](https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/)
  names him among the 99th Infantry Battalion officers selected for
  further OSS training. Substantive digits in the record agree with
  the index’s shortened officer field after a prefix variation;
  this is not an exact Army enlistment hit. A 1940 fraternity
  pledge notice records an affiliation, not a paid job or degree.
- **Unresolved:** The [official French finding aid](https://www.servicehistorique.sga.defense.gouv.fr/en/node/1488954)
  documents a Colonel Paul Ély candidate’s military career but does
  not tie it directly to the indexed OSS dossier. Both Ellmann
  originals remain separate; the unmarked row does not inherit
  the Navy-marked row’s Harvard claim. The two Pearce S. Ellis
  Jr. exact-field returns have substantively different names; one
  additionally has a malformed date. All **18** saved newspaper
  pages were inaccessible and none was counted as inspected.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,381 |
| Profiles still lacking a first inspection | 552 |
| Inspection gaps on page 135 | 26 |
| Profiles with verified named employers | 768 |
| Profiles with verified affiliations or status | 1,909 |
| Profiles assessed for archival follow-up | 23,408 |
| Citation records / unique source documents | 12,867 / 7,947 |

All **855** Python tests passed. The new discovery-history test
checks that two previously recorded discovery entries can precede
a first actual source inspection without skipping attempt numbers
or accepting a prior substantive review. SQLite integrity, foreign
keys, citations, original separation, chronology and protected
field masking also passed. Full status counts are in the
[coverage report](research_coverage.md). This working checkpoint
was not built for the website or deployed.

Resume with the private Batch 1239 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 135 --limit 46
```
