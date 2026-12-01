# Batch 1204: page 144 Army, naval, and education records

This checkpoint adds **25** source reviews and **13** cited findings
(**4 high**, **9 qualified medium**) after the separate
[Fernald opening](research_batch_1204_fernald.md). No one was added
to the verified named-employer count by these three bundles.

- **17** exact Army comparisons: **4** accepted, **12** held, **1**
  unrelated protected-field match rejected. The four findings are a
  student category for Fosco Ferrari, a performance occupation for
  Thad A. Ferrell, a route-work category for Pasquale Fescine, and
  a machinist category for Carl L. Fetzer. These records do not name a
  school or employer. A June 1946 Army card cannot establish Walter W.
  Ferguson’s earlier work; the two Frank Ferrara dossiers stay separate.
- The [February 1937 Spanish naval order](https://www.boe.es/gazeta/dias/1937/02/22/pdfs/GRP-1937-53.pdf#page=6)
  names **José Fernández Dopico** aboard *Lepanto* before directing
  his reassignment to *Alcaudón*. These are two earlier military
  assignments, neither a civilian employer nor an immediate OSS role.
  The date is the order date, not an assumed effective or boarding date.
  The same order moves candidate **Eduardo Alcobilla Fernández**
  from *Almirante Antequera* to *Pilar*. A roster later supplies a
  radio-electrician category. All three Eduardo findings are qualified:
  the index’s “A.” is not independently expanded, and a different
  Eduardo Fernández appears among French-recognized servicemen.
- **Palmyre Fernandez**, **Guy Ferrand**, and **Pierre Ferry** now
  have item-level wartime identity or file leads, but no reliably
  dated earlier job. The French defense file in the Palmyre finding
  aid was not itself inspected. Ferrand’s radio skill in the Army
  history does not establish his earlier work.
- [NASA’s Langley history](https://www.nasa.gov/wp-content/uploads/2023/03/sp-4305.pdf#page=348)
  dates **Antonio Ferri’s** scientific leadership at Guidonia before
  his command of the *Spartaco* formation and his July 1944 OSS contact.
  Both are qualified because the index filing lacks a comparable grade
  or other corroborating identifier. NACA is later and excluded.
- **Seto G. Feun’s** Army entry on April 25, 1941 is supported by
  the unique initialized Army entry and the independently stated date
  in [his veterans’ profile](https://www.caww2.org/profile16). The
  shortened protected field did not match; the linkage is name and
  chronology, and no details from the neighboring biographies are used.
  The Canton school is a qualified student affiliation, not an employer.
  **Loren W. Fessler’s** Army-grade and wartime role fit his later
  smokejumper account; no pre-OSS firefighting job was inferred.

| Measure | Working count |
| --- | ---: |
| Linked printed index rows | 23,978 / 23,978 (100%) |
| Active profiles with a recorded research attempt | 23,933 / 23,933 (100%) |
| Active profiles with a recorded source inspection | 22,691 / 23,933 |
| Verified named employers | 750 / 23,933 (3.1337%) |
| Verified affiliations or other eligible statuses | 1,835 / 23,933 (7.6672%) |
| Assessed for archival follow-up | 22,757 / 23,933 (95.0863%) |

Research counts: **0** not started; **945** in progress; **277**
candidate found; **3,820** identity review; **258** temporal review;
**551** verified employer; **439** documented earlier employer;
**3,531** occupation-only; **650** conflicting sources; **1,150** no
reliable result after protocol; **2** access blocked; **11,948** require
archival review; **362** completed. Claim grades: **2,113** confirmed,
**6,942** high, **4,635** medium, **535** low, **514** conflicting, and
**5** unresolved. There are **12,381** citations and **7,559** unique
source documents.

There are **1,242** active profiles with no positive source-inspection
count, including **20** page 144 cases (**18** in progress; **2**
candidate found). Next: check those records, including the separate
Italian namesakes for Pietro Ferraro and any accessible primary copy of
the newspaper leads. The [Italian intelligence service’s journal](https://gnosis.aisi.gov.it/Gnosis/Rivista49.nsf/ServNavig/12)
names a magnesium-industry appointment for a wartime Pietro Ferraro.
That dated lead is not attached to the index pending disambiguation.
Sources may require archival review. Neither
first-pass coverage nor any logged inspection constitutes a finished
historical biography.

SQLite integrity and foreign keys passed. All **849** tests passed
after freeing local disk space; a prior run failed while creating a
temporary SQLite database. Only the rebuildable local preview was
removed. This checkpoint did not rebuild or deploy the
[published site](release_batch_1201_page444.md).

## Resume

Use private `research/backups/batch1204-page144-source-reviews.sqlite`
or replay these bundles on a copy of the Fernald checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page144-army_batch-1204_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1204_page144_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page144-documentary_batch-1204_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page144-service_batch-1204_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 144 --limit 50
```
