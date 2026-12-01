# Batch 1237: Page 134 opening

This checkpoint adds **19** first source inspections, **10** citation
records (**three** newly counted distinct documents), **14** findings
(eleven high-confidence and three qualified medium-confidence), and
**16** separate exact-field decisions. No original personnel dossier
was examined.

- **Thomas Hopkinson Eliot:** The [congressional biographical directory](https://www.govinfo.gov/content/pkg/GPO-CDOC-108hdoc222/pdf/GPO-CDOC-108hdoc222-4-5.pdf#page=15)
  records earlier Labor Department and Social Security Board work, a
  1937–1938 Harvard lectureship, elected office, and wartime assignments.
  His National War Labor Board chairmanship of the appeals committee
  is the likely immediate predecessor, **not** a proven direct
  transfer: both the end of the board role and known OSS service
  are dated only to 1944. The qualified government role is separate
  from his documented Harvard employment. The VCU career chronology
  repeats the official directory and was not treated as independent
  corroboration.
- **Einar A. Eliassen:** [Bolland’s published battalion history](https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/),
  pp. 105–106, gives his exact name and agrees on the distinct
  protected index field. It documents selection from the 99th
  Infantry Battalion for additional OSS training, not a dated
  transfer order, civilian workplace, or the timing of the
  different recorded grades.
- **Earlier work categories:** Six Army classifications were attached
  only with documented identity and date, including Miltiades G.
  Eliopoulos’s April 1942 mail-carrier category and Everett M. Eller’s
  April 1941 farm-work category. The card does not name an employer
  or show that either role was the immediate predecessor.
- **Held matches:** Two padded comparisons for Roy A. Elliott do not
  establish which record belongs to his filing. The Albert G. Ellis
  hit contains an implausible age marker. Gus Eliopoulos is named in
  group and memorial rosters, but the retrieved Army name differs
  substantively. No work category was assigned from these holds.
  Robert M. Elliot and Robert M. Elliott remain separate originals
  and profiles. The literal name census treats suffix-only and
  no-middle-marker entries separately from agreeing initials.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with recorded attempts | 23,933 / 23,933 |
| Active profiles with documented source inspections | 23,337 |
| Profiles still lacking a first inspection | 596 |
| Inspection gaps on page 134 | 26 |
| Profiles with verified named employers | 766 |
| Profiles with verified affiliations or status | 1,904 |
| Profiles assessed for archival follow-up | 23,367 |
| Citation records / unique source documents | 12,839 / 7,924 |

All **854** Python tests passed. SQLite integrity, foreign keys, source
citations, chronology flags, separate-original checks and protected
field masking also passed. The [coverage report](research_coverage.md)
lists all confidence and disposition counts. This research checkpoint
was not built for the website or deployed.

Resume with the private Batch 1237 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 134 --limit 46
```
