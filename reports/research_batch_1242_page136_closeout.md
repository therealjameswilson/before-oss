# Batch 1242: Page 136 closeout

This checkpoint adds **21** first source inspections, **two**
medium-confidence findings and **13** citation records (**ten** newly
counted unique documents). All **46** printed entries and **46**
active profiles on PDF page 136 now have a recorded inspection.

- **William C. Emker:** [Geppert’s chapter](https://www.academia.edu/332272/_Dear_Adolf_Locating_Love_in_Nazi_Germany)
  and the [Fondation Auschwitz bulletin](https://www.auschwitz.be/images/_bulletin_trimestriel/dt54-55.pdf#page=59)
  connect the indexed name to Willy or Wilhelm Eucker. [Seifert’s
  historical account](https://www.kfsr.info/2018/07/blut-bis-an-die-ellenbogen-gandesa-a-ebro-1938-aus-mediziner-rassenschaender-interbrigadist-hans-serelman-der-deutsche-arzt-des-maquis-von-konstantin-seifert/)
  cites Eucker’s memoir for his 1938 role as a medical orderly in
  the Thälmann Battalion in Spain. The bulletin separately reports
  forced labor in North Africa before OSS recruitment. These accounts
  share a memoir as a source, and neither reported role establishes a
  civilian employer or an immediate pre-OSS assignment. The full
  memoir has not yet been inspected.
- **Takeo R. Eno:** A [Military Intelligence Service registry](https://java-us.org/wp-content/uploads/2023/09/7.pdf#page=21)
  lists a Takeo Eno in the September 1944 Fort Snelling cohort. It
  lacks the printed middle initial and an independently linked first
  OSS posting; it remains a candidate, not a public affiliation.
- **Other unresolved cases:** George W. Engl and George W. England
  remain separate filings in the possible-duplicate group. Neither
  the British SOE officer Robert William English nor U.S. Navy
  Rear Admiral Robert Henry English is attached to the unmarked
  Robert English original without independent corroboration.
  All **24** saved newspaper pages were inaccessible and excluded
  from inspection counts. No original indexed personnel dossier
  was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,450 / 23,933 |
| Profiles still lacking a first inspection | 483 |
| Inspection gaps on pages 136 / 137 | 0 / 45 |
| Profiles with a verified named employer | 769 |
| Profiles with verified affiliations or status | 1,913 |
| Profiles assessed for archival follow-up | 23,471 |
| Citation records / unique source documents | 12,903 / 7,974 |

All **855** Python tests passed. SQLite quick check, foreign keys,
claim citations and protected-field checks passed. Status and
confidence totals are in the [coverage report](research_coverage.md).
This working checkpoint has not been built for the public site
or deployed.

Resume from the private Batch 1242 database:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 137 --limit 46
```
