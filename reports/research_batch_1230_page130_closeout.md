# Batch 1230: Page 130 closeout

This batch records **27** first documented source inspections and
**17** citation records. All **46** printed entries on page 130 now
have an inspection on record. No new affiliation or employer claim
was published, and no physical personnel file was examined.

- **Edward A. Dyro, two original filings:** The [Signal Corps OCS roster](https://www.armysignalocs.com/classes/ww2/42_13.html)
  lists Edward Anton Dyro in the class graduating December 31, 1942.
  [Waldemar Grabowski](https://przystanekhistoria.pl/download/166/75499/Biuletyn8-92011popr.pdf#page=105)
  places a U.S. lieutenant Edward Dyro at the Polish Specialists School
  in London. Neither record identifies which OSS filing it concerns,
  when he entered OSS, or what civilian work he did. The unnumbered
  second-lieutenant filing and the separately numbered original remain
  distinct pending signed orders or paperwork.
- **Forrest G. Eakman:** The [June 1921 Department of Commerce register](https://leehite.org/callbooks/Amateur_Radio_Stations_of_the_US_June_1921.pdf#page=183)
  records his name in the amateur-station register, not as a paid radio
  worker. The index note “also AS” remains uninterpreted. A comparison-only
  numeric match with a substantively different Army name was rejected.
- **Pierce Earle:** [Union reporting](https://www.worldradiohistory.com/Archive-All-Music/International-Musician/40s/International-Musician-1942-03.pdf#page=26)
  and a [1938 recording credit](https://mainspringpress.org/wp-content/uploads/2026/01/RUST_JRR-6.pdf#page=352)
  support a musician of that name, not a documented link to the OSS
  captain’s filing. The recording credit is not an employment contract.
- **Other archival holds:** The two John A. Dykes filings and the James
  W. Early and Earley filings remain separate. All **26** saved Library
  of Congress press pointers for eight profiles were inaccessible in this
  pass. Their pages were not counted as inspected, and the leads remain
  open. File requests identify specific corroborators for each profile
  rather than declaring that a prior occupation did not exist.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with at least one documented source inspection | 23,186 |
| Profiles still lacking a first documented inspection | 747 |
| Inspection gaps on page 130 | 0 |
| Inspection gaps on page 131 | 45 |
| Profiles with verified named employers | 762 |
| Profiles with verified affiliations or status | 1,878 |
| Profiles assessed for archival follow-up | 23,227 |
| Citation records / unique source documents | 12,721 / 7,830 |

See the [coverage report](research_coverage.md) for the full status and
confidence breakdown. This checkpoint was not built for the website
or deployed.

Resume with the private Batch 1230 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 131 --limit 46
```
