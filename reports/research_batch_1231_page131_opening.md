# Batch 1231: Page 131 opening

This checkpoint adds **19** first documented source inspections, **14**
findings (**6 high-confidence, 8 qualified**), and **17** citation records
representing **14** newly counted unique source documents. It confirms
one more named employer. No original personnel dossier was inspected.

- **Lee E. Echols:** [Yuma County](https://www.yumacountysheriff.org/sheriff-echols.htm)
  names Lee Elmer Echols as a U.S. Customs officer from age 21. A
  [Congressional tribute](https://www.govinfo.gov/content/pkg/CREC-1995-01-19/html/CREC-1995-01-19-pt1-PgE132-2.htm)
  links him to OSS and also mentions Navy service. U.S. Customs is an
  earlier documented employer. The sources do not establish whether
  Navy duty intervened or what assignment immediately preceded OSS.
- **Frank Eberflus:** A [family interview](https://pvtimes.com/community/declassified-world-war-ii-photos-remain-family-mystery/)
  describes prior truck driving, consistent with the broader civilian
  driving category in his exact-field Army match. No trucking firm is
  named. Retrospective accounts cite 1941 and 1942 Army starts; the
  matched Army entry is dated June 1943. The original service sequence
  is unresolved.
- **Alexander G. Edeleanu:** [Geneva’s contemporary register](https://www.unige.ch/archives/aap/application/files/4917/3885/3635/1939_A_1943.pdf#page=90)
  lists Alexandre Edeleanu in its Faculty of Sciences. The obituary
  independently links the full name, Geneva and OSS and also describes
  studying at Northwestern. The latter finding is qualified pending
  academic records. Neither institution is recorded as an employer.
- **Maurits E. Edersheim:** His [obituary](https://www.legacy.com/us/obituaries/nytimes/name/maurits-edersheim-obituary?id=29159136)
  documents Paris studies before his 1940 emigration and then Army
  and OSS service. A uniquely matching initialized Army entry agrees
  with his age and Dutch nativity and is dated March 1942. The title
  of the school, first OSS date and directly preceding unit remain open.
- **Eight Army categories:** The comparison documents categories in
  manufacturing, painting, student status, undertaking, hospitality,
  railway work and paper-making. Those categories do not name an
  employer or prove a job title or the individual's OSS entry date.
  Two substantively different exact-field matches were rejected; a
  spacing-only lead and two common-name candidates remain in review.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with at least one documented source inspection | 23,205 |
| Profiles still lacking a first documented inspection | 728 |
| Inspection gaps on page 131 | 26 |
| Profiles with verified named employers | 763 |
| Profiles with verified affiliations or status | 1,883 |
| Profiles assessed for archival follow-up | 23,245 |
| Citation records / unique source documents | 12,738 / 7,844 |

All **854** Python tests passed. SQLite integrity, foreign keys,
claim citation presence, and the protected-field scan also passed.
The [coverage report](research_coverage.md) records the complete claim
and disposition counts. This checkpoint was not built for the website
or deployed.

Resume with the private Batch 1231 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 131 --limit 46
```
