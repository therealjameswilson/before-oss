# Batch 1250: Page 140 closeout

This checkpoint records the final **24** first source inspections on
page 140 and adds **8** cited findings (**2 confirmed**, **5 high**,
**1 medium**). All **46** printed rows and active profiles on the page
now have a documented first inspection. Identity and archival follow-up
remain open where the evidence does not support a conclusion.

- **Marcel Henri Faivre:** French military [network](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=235)
  and [Resistance](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_F.pdf#page=28)
  inventories connect the full name Marcel Henri Julio Faivre to
  dossier GR 28 P 4 171/79. His [signed account of the 1942 events](https://www.bibert.fr/JAB3_fichiers/1943_08_01%20Les_Cahiers%20Fran%C3%A7ais%2003.pdf#page=64),
  published in 1943, records his role as a Resistance deputy in Algiers.
  The [Humathèque inventory](https://archives.humatheque-condorcet.fr/archive/fonds/FRCC_119266/inventaire?RECH_eadid=FRCC_119266&pagination=100&type=basic)
  describes his role in founding the Corps francs d’Afrique, earlier
  Free French service, and his subsequent postings to General de Gaulle’s
  cabinet in Algiers and the BCRA in London. These are not civilian
  employment. Allied Sussex service does not date a formal OSS accession.
- **Maurice Fanelli:** The [May 1944 OSS Board
  report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=21),
  item XXXIII, documents Regular Army entry in 1939 and his March 1944
  reassignment to OSS from an Army replacement center in North Africa.
  It does not name a civilian employer or identify the center more
  precisely. The separate Angelo F. Fanelli filing remains distinct.
- **Elmer G. Faltin and unresolved records:** The [Illinois Tech news
  inventory](https://repository.iit.edu/islandora/object/islandora%3A16482/datastream/OBJ/view#page=55)
  supplies a qualified Signal Corps training lead, not school employment
  or a confirmed chronology relative to OSS. Josephine Falci’s literal
  Army-name candidate did not pass the auxiliary-corps identifier
  comparison. The undated Fortunato Fanale art index does not establish
  an employer. Frederick Fall’s two saved postwar newspaper leads remain
  unverified. No original A1-224 personnel dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,630 / 23,933 |
| First-inspection gaps overall / page 140 / page 141 | 303 / 0 / 45 |
| Profiles with a verified named employer | 775 |
| Profiles with verified affiliation or status | 1,928 |
| Profiles assessed for archival follow-up | 23,647 |
| Citation records / unique source documents | 13,017 / 8,059 |

All **860** Python tests passed, as did the replay, SQLite integrity,
foreign-key, claim citation and protected-field checks. See the
[coverage report](research_coverage.md) for exact
confidence and status totals. This checkpoint was not built or deployed
to the public site. The Army name census and exact-field comparison for
page 141 have been verified against the pinned official bulk data.

With the private Batch 1250 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 141 --limit 46
```
