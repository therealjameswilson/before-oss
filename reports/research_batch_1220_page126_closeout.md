# Batch 1220: page 126 source-inspection closeout

Saved **29** first source inspections and **3** qualified findings.
All **46** printed page 126 originals now have an inspection:
**24** identity reviews, **11** archival reviews, **6** occupation
or status outcomes, **3** temporal reviews, **1** conflict and
**1** verified employer outcome. No physical dossiers were reviewed.

- A [March 1940 letter](https://www.img.unibe.ch/e40437/e40444/e153944/section154575/files154583/CorrespondenceHenryE.Sigerist-GregoryZilboorg_ger.pdf#page=89)
  signed by **Kathleen Duffield** documents her work as Gregory
  Zilboorg’s secretary. A [1932 Columbia finding aid](https://findingaids.library.columbia.edu/pdf/cul-6304207.pdf#page=14)
  independently names a Kathleen Duffield who typed a manuscript,
  but neither source establishes the index’s middle initial **A.**
  or her first OSS appointment. The secretarial role is qualified;
  no employment by Columbia or a hospital is inferred.
- **Roley J. Dufrene** appears in the [30th Infantry Division history](https://www.indianamilitary.org/30TH/References/001-Workhorse/001.pdf#page=13)
  as a private with the 120th Infantry. A [regimental roster](https://www.indianamilitary.org/30TH/UNITS/120Inf/120th-Book.htm)
  matches the protected field and dates the affiliation to October
  1944. The first OSS order was not found, so the relationship of
  the two assignments is uncertain.
- **Alexander N. Dukas** is supported by a [published obituary](https://www.washingtonpost.com/archive/local/2001/04/14/obituaries/74ae07cd-912e-44e0-a036-29edc4ccef2e/)
  as an Army officer assigned to OSS. A [state roster](https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-d)
  conflicts with the obituary’s birth chronology. The broad Army
  pathway is shown with a qualification; the roster’s artillery
  posting is not attributed.
- [Congressional award legislation](https://www.govinfo.gov/content/pkg/STATUTE-72/pdf/STATUTE-72-PgA159-3.pdf#page=21)
  supports **William E. Duggan’s** later Marine Corps context,
  but provides no early commission date or civilian job.
  The two **Jeanne S. Duiker** profiles and **Jeanne Duker** are
  still separate. No identity, first posting, or employer is
  transferred between them.

| Working data | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,933 / 23,933 (100%) |
| Active profiles with a recorded source inspection | 23,010 / 23,933 (96.1434%) |
| Profiles with a verified named employer | 758 / 23,933 (3.1672%) |
| Profiles with a verified affiliation or status | 1,858 / 23,933 (7.7633%) |
| Profiles assessed for archival follow-up | 23,070 / 23,933 (96.3941%) |

**923** still lack a recorded inspection, including **43** on page 127.
See the [coverage report](research_coverage.md) for all dispositions and
confidence counts. There are **717** possible duplicate groups, **739**
conflict flags, **12,533** citations, **7,672** unique documents and
**37,047** claim-source links. No new oil-company employer was verified.

SQLite integrity and foreign-key checks passed. The retained private
checkpoint has all **29** new attempts. Relative to
[Batch 1215](release_batch_1215.md), the research checkpoint adds **116**
first inspections and **28** findings.

Resume from `research/backups/batch1220-page126-closed.sqlite`, or replay
on the Batch 1219 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page126-closeout_batch-1220_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 127 --limit 50
```
