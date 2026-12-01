# Batch 1234: Page 132 closeout

This checkpoint adds **28** first documented profile inspections,
**20** citation records (**19** newly counted distinct documents),
**four** published findings (one confirmed and three high confidence),
and **one** medium-confidence lead withheld pending identification.
All **46** printed entries, linked to **44** active profiles on page
132, now have a documented source inspection. No original personnel
dossier was examined.

- **Charles Farwell Edson Jr.:** The [Wisconsin faculty memorial](https://history.wisc.edu/people-main/in-memoriam/)
  records his 1938 appointment as assistant professor of history and
  describes the interruption of his teaching by wartime U.S. Army
  service. That makes the University of Wisconsin his last documented
  civilian employer before Army service. [NARA’s Entry 211 description](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-211.html)
  identifies him as an OSS officer in Athens in 1945. It does not
  establish the first Army posting or a direct transfer from the
  university to OSS.
- **Education and research affiliation:** Separate records document
  Stanford undergraduate study, Harvard graduate study, and
  [1935–1938 membership at the American School of Classical Studies
  at Athens](https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1939-1980-appendices).
  None is treated as paid work. The unsuffixed Box 212 filing remains
  distinct from the Jr. filing.
- **Charles N. Egri:** A [museum checklist](https://s3.amazonaws.com/tjmassets/20210331_ModernLook_PressChecklist_Screen.pdf#page=3)
  credits Charles Egri with a 1939 magazine cover, but neither the
  checklist nor the veterans exhibition independently corroborates
  the middle initial or an OSS assignment. The work is retained as
  a candidate, not published as a pre-OSS job.
- **Other archival holds:** The paired Edminster and Edmonston
  filings remain separate. The 1939 padded Elmer C. Ego Army
  comparison remains a lead, not a match. No employer was
  attributed to Arthur D. Eggleston, Dick Eerdmans or Theodore
  Ehrenreich from namesake or postwar sources. All **22** saved
  press images for six profiles were inaccessible and not counted
  as inspected.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,275 |
| Profiles still lacking a first inspection | 658 |
| Inspection gaps on page 132 | 0 |
| Inspection gaps on page 133 | 43 |
| Profiles with verified named employers | 765 |
| Profiles with verified affiliations or status | 1,890 |
| Profiles assessed for archival follow-up | 23,307 |
| Citation records / unique source documents | 12,799 / 7,897 |

All **854** Python tests passed. SQLite integrity, foreign keys,
citations, privacy, claim chronology flags, and the distinct counts
of originals and profiles also passed. The [coverage report](research_coverage.md)
gives the full confidence and disposition counts. This checkpoint
was not built for the website or deployed.

Resume with the private Batch 1234 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 133 --limit 46
```
