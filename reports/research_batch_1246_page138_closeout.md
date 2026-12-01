# Batch 1246: Page 138 closeout

This checkpoint adds **19** first source inspections, **4** cited
findings (**3 high**, **1 medium**) and **18** citation records
(**15** newly counted unique documents). All **46** printed rows
and **46** active profiles on page 138 now have a documented first
inspection. That does not settle the profiles that still need
identity or archival follow-up.

- **Obie L. Etheridge:** The [Caller-Times obituary](https://www.legacy.com/us/obituaries/caller/name/obie-etheridge-obituary?id=10602627)
  says he was both in law school at the University of Texas and
  a Texas Legislature clerk at the time of his 1943 draft. The
  [January 1943 House Journal](https://www.lrl.texas.gov/scanned/HouseJournals/48/01121943_1_1.pdf#page=12)
  documents the Speaker’s authority to appoint paid clerks; it
  does not itself name Etheridge. A [National Park Service
  study](https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm)
  cites his oral history and independently connects that name
  with OSS. The clerkship is his **last documented civilian
  employment before military service**. The sequence through
  Army training and Chicago language study is recorded separately.
  No immediate pre-OSS posting or transfer date is asserted, and
  neither university is named as an employer.
- **Pierre Escot:** The [1944 French network finding aid](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=123)
  cross-references a [Resistance registration](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_E.pdf#page=73).
  They offer two concrete pull references but do not identify
  the OSS captain conclusively. The [similarly named colonial
  officer](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_REP_4YE_0.pdf#page=37)
  died in 1916; a wartime use of Escot as an alias was also
  distinguished from a match to this printed name.
- **Names and access:** The Army name comparison was not used to
  transfer a civilian category to a different or uncorroborated
  namesake. Robert V. and Robert N. Ettinger were kept separate.
  The three saved Library of Congress newspaper pages for Charles
  J. Eubank, James R. Eubank and Albert C. Evans returned HTTP 403
  and were not counted as inspected. No original A1-224 personnel
  dossier was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,541 / 23,933 |
| First-inspection gaps overall / on page 138 / on page 139 | 392 / 0 / 46 |
| Profiles with a verified named employer | 772 |
| Profiles with verified affiliation or status | 1,921 |
| Profiles assessed for archival follow-up | 23,560 |
| Citation records / unique source documents | 12,959 / 8,017 |

The bounded Army inspector now supports repeated printed-row
arguments in one checksum-verified pass. Regression tests cover
identical first-and-last-name prefixes without merging their
printed rows, whole-token comparison, and a per-row candidate
limit. All **860** tests passed. Exact confidence and status
counts are in the [coverage report](research_coverage.md). The
website was not rebuilt or redeployed from this checkpoint.

With the private Batch 1246 checkpoint and pinned Army archive selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 139 --limit 46
python3 -m scripts.inspect_army_name_card_context --database "$CHECKPOINT" --archive "$ARMY_ARCHIVE" --page 138 --row 35 --row 36 --max-matches 6
```
