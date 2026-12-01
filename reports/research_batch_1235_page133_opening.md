# Batch 1235: Page 133 opening

This checkpoint records **18** first documented profile inspections
and **one** follow-up, **18** citation records (**14** newly counted
distinct documents), and **16** findings: nine published at high
confidence, six qualified medium-confidence findings, and one
medium-confidence lead withheld pending identity review. No
original personnel dossier was examined.

- **Leif Eide and Olav J. Eide:** [Matthew T. Bolland’s published
  history](https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/),
  pp. 105–106, lists both men among 99th Infantry Battalion members
  sent for additional OSS training. The two roster entries each
  match a different protected field in the OSS index. The roster
  spells the second given name *Olaf*; the original *Olav* remains
  recoverable. The unit is documented without assuming an exact
  effective date or earlier civilian employer.
- **Robert Brainerd Ekvall:** His [oral history](https://www2.wheaton.edu/bgc/archives/transcripts/cn092t01.pdf#page=13)
  places OSS recruitment on his return voyage from wartime
  internment. He recalls serving in OSS before receiving an Army
  commission. His earlier Christian and Missionary Alliance work
  is a separate affiliation; no salary, employment contract, or
  immediate transfer from the mission is claimed. The year of
  return differs across sources and the exact OSS entry date is open.
- **Julio J. Eiguren:** [The Fighting Basques study](https://buber.net/Basque/2020/11/30/fighting-basques-objective-burma-julio-eiguren-the-basque-spy-who-did-not-exist/)
  dates the Army-to-OSS transfer to February 14, 1944; a matched Army
  record dates entry to April 13, 1942 and records aircraft building
  as a civilian work category. No manufacturer or final Army unit
  is established. The reproduced transfer image was inaccessible,
  so the transfer date is attributed to the authors.
- **Ingvalg O. Eidsheim:** The [declassified award list](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=113)
  confirms the Norwegian naval officer as Ingvald. Earlier naval
  service is documented; the evidence does not establish direct
  OSS employment or a prior civilian shipping company.
- **Unresolved leads:** Elizabeth Eiselen’s documented Wellesley
  position is withheld pending an independent OSS crosswalk. The
  Robert Eisenberg candidate remains held. A substantive Army-name
  conflict is logged against both William E. Eisemann originals
  and separately against John J. Eldracher. Neither row 23 nor
  row 24 has been deleted or changed. The Lorenz Eitner follow-up
  does not replace his earlier documentary study finding.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,293 |
| Profiles still lacking a first inspection | 640 |
| Inspection gaps on page 133 | 25 |
| Profiles with verified named employers | 765 |
| Profiles with verified affiliations or status | 1,897 |
| Profiles assessed for archival follow-up | 23,325 |
| Citation records / unique source documents | 12,817 / 7,911 |

All **854** Python tests passed, as did SQLite integrity, foreign
keys, claim citation validation, and value-level protected-field
checks. The [coverage report](research_coverage.md) gives the
current confidence and disposition counts. This research
checkpoint was not built for the website or deployed.

Resume with the private Batch 1235 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 133 --limit 46
```
