# Batch 1243: Page 137 opening

This checkpoint adds **14** first source inspections, **17** cited
findings (**13** high, **four** medium) and **11** citation records
(**eight** newly counted unique documents). Of **10** exact-field
decisions, **seven** were accepted and **three** kept as plausible
without transferring the held record’s occupation. Three distinct
saved newspaper pages were inaccessible; none counted as inspected.

- **Eero Olavi Erkko:** [Jensen-Eriksen’s study](https://helda.helsinki.fi/server/api/core/bitstreams/0643d7b4-db36-4025-a708-a637b35ca499/content#page=6)
  draws on letters and contemporary records to name Atlantic Refining
  Company in Philadelphia, earlier chemistry-assistant employment,
  a state chemical laboratory appointment, and the purchasing post
  at Oy Alkoholiliike Ab. It also dates the separate Finnish Nitrogen
  Office directorship to 1939. [Kortti’s study](https://helda.helsinki.fi/server/api/core/bitstreams/10908bd5-a098-49b2-a490-78b1d420b5c7/content#page=7)
  identifies the exact person in an OSS contact pathway after he
  moved to the United States. It does not prove when he joined OSS,
  whether he was an employee, or what his last civilian employer was.
  The Philadelphia role meets the Oil Companies listing rules but is
  not on the live site yet.
- **Philippe Erard:** The [Musée de l’Ordre de la Libération](https://www.ordredelaliberation.fr/fr/compagnons/philippe-ragueneau)
  identifies the alias as Philippe Ragueneau. The [Archives nationales](https://rdf.archives-nationales.culture.gouv.fr/garance/entities/agent/050221/)
  independently links the French captain to a joint Allied team with
  an OSS officer. Earlier assignments were kept separate from HEC
  attendance and reported commercial work in Algeria, for which no
  employer was named.
- **Graham Erdwurm:** The later [OSS headquarters record](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf#page=57)
  corroborates the numeric part of the shorter index officer field.
  A separate, unique literal card in the [Army bulk record](https://catalog.archives.gov/id/1263923)
  records entry as a private in June 1941 and a broad civilian category.
  These are different records and fields; neither identifies a civilian
  employer or dates a direct Army-to-OSS transfer.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,464 / 23,933 |
| Profiles still lacking a first inspection | 469 |
| Remaining first inspections on page 137 | 31 |
| Profiles with a verified named employer | 770 |
| Profiles with verified affiliations or status | 1,918 |
| Profiles assessed for archival follow-up | 23,485 |
| Citation records / unique source documents | 12,914 / 7,982 |

The bounded Army name-context inspector replays the Erdwurm search
against the checksum-verified archive without returning serial numbers.
It refuses overbroad matches and rejects invalid record widths. The
full suite passed **858** Python tests on a fresh run after one
transient SQLite I/O error on the initial run. The published citation,
employment and student-classification checks passed;
no public or qualified claim is missing a citation. Status and
confidence counts are in the [coverage report](research_coverage.md).
This working checkpoint was not built or deployed to the website.

With the private database and Army input configured locally:

```sh
python3 -m scripts.inspect_army_name_card_context --database "$CHECKPOINT" --archive "$ARMY_ARCHIVE" --page 137 --row 12 --max-matches 1
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 137 --limit 46
```
