# Batch 1255: Page 143 closeout

This checkpoint records the final **24** first source inspections on
page 143 and **2** cited, medium-confidence findings. All **46** active
profiles linked to **46** printed rows on the page now have a documented
first inspection. This is not a claim that their prehistories are complete.

- **Jean-Marie Felip:** The [French defense archive
  inventory](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=354)
  places his personal dossier under OSS-attached networks and
  cross-references a [Resistance homologation
  file](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_F.pdf#page=126).
  The French and U.S. indexes support the identity. The file date range
  is not a service period. Neither original dossier was examined and
  no prior assignment or employer was attributed.
- **Ronslow P. Fenner:** The [1942 Oranges
  Directory](https://www.digifind-it.com/maplewood/data/city-directories/1942/1942_p5.pdf#page=41)
  lists him as a bookkeeper in New York without naming an employer.
  The Army card agrees on the unusual full name, county and general
  occupational field; it reports a September 1942 entry as a private.
  The [OSS interview
  index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=7)
  places him in Algiers as a first lieutenant. The transfer date,
  progression in rank, and last civilian or Army role remain unverified.
- **Separate originals:** Roger Feniès’s possible French Resistance
  match and Arthur P. Felton II’s private-grade Army card are held for
  independent corroboration. The three Ferguson originals with given
  name James remain separate; a padded-field lead is not an exact match.
  Saved newspaper pointers were not counted as inspected. No original
  A1-224 dossier or new oil-company employer was verified.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,748 / 23,933 |
| First-inspection gaps overall / page 143 / page 145 | 185 / 0 / 46 |
| First-inspection gaps among classified commissioned officers | 13 |
| Profiles with verified employment or self-employment | 777 |
| Profiles with verified affiliation or status | 1,939 |
| Profiles assessed for archival follow-up | 23,759 |
| Citation records / unique source documents | 13,072 / 8,097 |

All **862** Python tests passed. Import replay, SQLite integrity, foreign
keys, claim-level citations, and protected-identifier checks passed.
The [coverage report](research_coverage.md) contains exact confidence and
research-status totals. This checkpoint did not rebuild or update
GitHub Pages.

Resume with the private Batch 1255 checkpoint:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 145 --limit 46
```
