# Batch 1233: Page 132 opening

This checkpoint adds **16** first documented profile inspections and
reviews **15** separately keyed Army candidates. It adds **17** citation
records (**13** newly counted distinct documents) and **13** findings:
**6** high-confidence, **5** qualified, and **2** withheld pending
identity or chronology review. No named civilian employer was added
and no physical dossier was inspected.

- **Winston W. Ehrgott:** The [Army history](https://arsof-history.org/articles/pdf/v14n2_oss_to_sf.pdf#page=7)
  traces his March 1942 call-up and Cavalry service before he joined
  the OSS Special Operations Branch. This establishes a preceding
  assignment at branch level, not a particular regiment or signed
  transfer date. His earlier New York National Guard service and
  participation in Byrd's 1926 Arctic expedition are separate.
  [Contemporary reporting](https://oregonnews.uoregon.edu/lccn/sn90066132/1927-04-20/ed-1/seq-1/)
  and a later account disagree over whether he was an aviator;
  neither establishes an airline employer.
- **Murray Ehrlich:** The dated Army record and [obituary](https://www.rill.com/obituaries/Murray-Ehrlich-255351)
  link his Army service to the person who volunteered for OSS.
  The obituary's enlistment age implies an earlier start than the
  date on the Army card. The card's civilian radio category does not
  name a workplace, and the obituary places Bendix and Boeing after
  the war.
- **Bob H. Eejima:** The [consolidated veterans' registry](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=20)
  explicitly keys him as civilian faculty at the **Navy** school in
  Boulder, not the Army language school. The official 1944 form gives
  Bob Hiroo Eejima. The roster does not date his appointment relative
  to OSS or establish a paying agency; the finding is held.
- **Pavel P. Egohoff:** The 1939 federal newsletter documents an
  institute affiliation and a Rockefeller fellowship for **Pavel
  Egoroff**. The index's different surname is not corrected, and the
  Sofia affiliation remains a candidate, not a verified OSS match.
- **Duplicate and common-name safeguards:** The two originals each
  for Eugene D. Edmunds and Robert B. Edris remain preserved; each
  pair already links to one profile and yields one research attempt.
  The conflicting Edmunds and Ehrenberger Army records supplied no
  employment. Three common-name comparisons were held, and six saved
  newspaper pages could not be opened or counted as inspected.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,247 |
| Profiles still lacking a first documented inspection | 686 |
| Inspection gaps on page 132 | 28 |
| Profiles with verified named employers | 764 |
| Profiles with verified affiliations or status | 1,889 |
| Profiles assessed for archival follow-up | 23,283 |
| Citation records / unique source documents | 12,779 / 7,878 |

All **854** Python tests passed. Database integrity, foreign key,
citation, original-row, chronology and protected-field checks also
passed. See the [coverage report](research_coverage.md) for the full
status and confidence breakdown. This checkpoint was not built for
the website or deployed.

Resume with the private Batch 1233 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 132 --limit 46
```
