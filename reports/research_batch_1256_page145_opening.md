# Batch 1256: Page 145 opening

This checkpoint adds **18** first source inspections, **13** cited
findings (**4 high**, **8 medium**, **1 conflicting**) and **13** Army
candidate reviews. Page 145 has **18 of 46** profiles with a documented
first inspection.

- **Henry Field:** The [university finding aid](https://atom.library.miami.edu/downloads/asm0072.pdf#page=3)
  and [museum staff bulletin](https://libsysdigi.library.illinois.edu/oca/Books2008-08/fieldmuseumnews/fieldmuseumnews09fiel/fieldmuseumnews09fiel.pdf#page=32)
  document Field’s work at the Field Museum of Natural History before OSS.
  The university gives 1934 for the start of his curatorship; the
  [museum retrospective staff roster](https://cajs.no/wp-content/uploads/2021/02/cajs-stephen-nash-Curators_Collections_and_Contexts_Anthropology-at-the-field-museum.pdf#page=274)
  gives 1936, while its narrative chapter uses assistant curator for the
  full tenure. The 1938 museum bulletin independently attests the curator
  title by then. The conflict is recorded without affecting the verified
  earlier employer. Oxford is education only. The 1941 presidential work
  is separate; the [State Department memorandum](https://history.state.gov/historicaldocuments/frus1945-50Intel/d75)
  describes a funding attachment, not evidence of civilian State Department
  employment. The first OSS appointment and any overlap remain open.
- **Don Y. Feurig:** The [obituary](https://www.muehlboettcher.com/obituaries/don-feurig)
  dates his Seymour High School graduation to 1939 and separately identifies
  his later Army–OSS service. The plumbing business is expressly post-service
  and was not assigned as an earlier employer.
- **Separate names and occupations:** [NARA Entry 210](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=133)
  identifies the wartime Jean Jerome Ffoulke file. Its date span does not
  prove an earlier employer or identify the other Gene J. filing as the
  same person. Temple R. Fielding’s printed R. is preserved and not silently
  replaced by the travel writer’s H. Eugene G. Finch’s Army category
  denotes mining and mining-machine work, not petroleum production. The
  military records yielded no verified oil-company employer.
  No physical A1-224 dossier or saved press pointer was counted as inspected.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,766 / 23,933 |
| First-inspection gaps overall / page 145 | 167 / 28 |
| Profiles with verified employment or self-employment | 778 |
| Profiles with verified affiliation or status | 1,941 |
| Profiles assessed for archival follow-up | 23,777 |
| Citation records / unique source documents | 13,090 / 8,111 |

All **862** Python tests passed. Import and decision replay, SQLite
integrity, foreign keys, claim-level citations, and protected-field checks
passed. Exact confidence and research-status totals are in the
[coverage report](research_coverage.md). First inspection is not
completed research. The public site was not rebuilt or deployed for
this checkpoint.

Resume with the private Batch 1256 checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 145 --limit 46
```
