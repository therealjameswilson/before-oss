# Batch 1229: Page 130 opening

The batch added **18** first documented source inspections, **16**
citation records (**12** newly counted distinct documents), and **12**
findings. Five are high confidence, five are qualified, and two
medium-confidence leads are withheld pending identification. No
physical personnel file was inspected and no new named employer was
verified.

- **Siewert Dymbe:** the [Denver Public Library roster](https://history.denverlibrary.org/sites/history/files/10th%20Mountain%20Division%20Name%20Index_1.pdf#page=199)
  places him in headquarters of the **99th Infantry Battalion
  (Separate)**. [Matthew Bolland’s history](https://dokumen.pub/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war-d-day-82nd-airborne-paratrooper-oss-special-forces-commander-of-operation-rype-9781636241210-9781636241227-1636241212.html)
  names him in the group selected from the 99th for further OSS
  training. The sequence is documented; the signed transfer date is
  not. A [1946 Vosselag account](https://www.vosselag.org/vossingen-1946-28thyr-no34-trans.pdf#page=38)
  describes his earlier gardening and park work in Milwaukee, and
  his August 1942 Army record gives a landscaping category. Neither
  identifies his civilian employer or makes his 1940 reported
  volunteering date the date of formal Army enlistment.
- **Army occupation categories:** the dated cards give earlier or
  qualified roles in printing, undertaking, metalwork, sales,
  communications and utilities, writing, and education. None names a
  specific business or school. An independently matched veteran record
  corroborates Albert W. Eaton's Army identity but not his employer.
- **Held leads:** Dutch sources name a Lieutenant Dyxhorn by surname
  in May 1940, but give no initials linking him to the OSS filing.
  [Period radio trade coverage](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-03-15-BC.pdf#page=33)
  identifies a Robert Eastman who moved to John Blair & Co. in 1943,
  but no independent evidence links the salesman to OSS. Both
  leads remain in review and add nothing to public employer counts.
- The Army records returned substantively different names for
  **William L. Earley Jr., Charles H. Earlwine, and Nicholas B. Eassa**.
  A separate exact-field William Earle hit lacks the middle information
  in that printed row. No employer, schooling, or service date was
  transferred from those comparisons.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with at least one documented source inspection | 23,159 |
| Profiles still lacking a first documented inspection | 774 |
| Inspection gaps on page 130 | 27 |
| Profiles with verified named employers | 762 |
| Profiles with verified affiliations or status | 1,878 |
| Profiles assessed for archival follow-up | 23,204 |

The [coverage report](research_coverage.md) contains the full
confidence and research-status breakdown. All **854** Python tests,
SQLite integrity and foreign-key checks, and the protected-field
review passed. This checkpoint was not built for the website or
deployed.

Resume with the private Batch 1229 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 130 --limit 27
```
