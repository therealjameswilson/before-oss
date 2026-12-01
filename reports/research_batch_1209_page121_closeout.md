# Batch 1209: page 121 source-inspection closeout

This checkpoint adds **26** individual source inspections and **3** cited
findings: **2 high** and **1 qualified medium**. All **46** printed page 121
rows have a recorded source inspection. They include **28** needing identity
review, **9** archival review, **6** occupation or status only, **1** earlier
employer, **1** completed and **1** needing temporal review. No physical
personnel dossier was inspected.

- **Paul C. Domke** taught English at Ming I Middle School through
  the Carleton-in-China program. [Carleton’s archives](https://gouldguides.carleton.edu/dgah-resources)
  give the placement, his complete name (Paul Cliff Domke) and class of 1940;
  the [Hoover finding aid](https://oac.cdlib.org/findaid/ark:/13030/kt000030m1)
  dates the teaching to 1937–1939 and documents the later observer mission.
  The teaching placement and student status are separated. The sources
  do not name a payroll employer, precise first OSS duty or a final prior post.
- The [contemporary byline and editorial note](https://www.lib.uchicago.edu/ead/pdf/century0913.pdf#page=14)
  identify **Mirko P. de Dominis** as a newspaper correspondent when he spoke
  on radio on May 24, 1934. The name probably matches **Mirko P. Dominis** in
  the OSS index. No signed wartime tie is established, and neither the station
  nor the broadcast sponsor is recorded as an employer. The occupation is
  qualified and excluded from default verified aggregates. The earlier legacy
  CIA query was not repeated; it is not treated as a source inspection.
- The [wartime OSS award table](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=108)
  names **Grace Dolowitz** as an American civilian in a SHAEF desk role.
  This supports the profile’s civilian classification, not a claim of
  employment before OSS. The printed index grade remains unchanged.
- The two **George J. Donish** originals and two **John L. Donnelly**
  originals remain separate. **Lucia Donnelley** has an official name lead
  but no verified occupational link of her own. No namesake's history or
  employer was assigned to any of these profiles.

## Working coverage

| Measure | Count |
| --- | ---: |
| Linked index rows | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,799 / 23,933 |
| Verified named employer | 752 / 23,933 (3.1421%) |
| Verified affiliation or status | 1,842 / 23,933 (7.6965%) |
| Assessed for archival follow-up | 22,859 / 23,933 (95.5125%) |

There are **1,134** remaining inspection gaps, including **42** on page 122.
Active claim counts: **2,113** confirmed, **6,953** high, **4,641** medium,
**535** low, **514** conflicting, **5** unresolved. The working statuses are
**552** verified employer, **440** earlier employer, **3,540** occupation or
status only, **362** completed, **1,150** no reliable result after protocol,
**11,971** archival review, **3,886** identity review, **258** temporal review,
**654** conflicting sources, **2** blocked by source access, **244** candidate
found, **874** in progress, and **0** not started. There are **717** possible
duplicate groups, **737** conflict flags, **12,424** source citation records,
**7,586** distinct documents, and **36,838** claim-to-source links.

SQLite integrity and foreign-key checks passed and all **853** Python tests
passed. This checkpoint is ahead of the independently verified Batch 1205
website by **88** source inspections and **14** cited findings. It adds no
new verified oil-company employment.

## Resume

Use private `research/backups/batch1209-page121-closed.sqlite`, or replay
on a copy of the Batch 1208 opening checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page121-closeout_batch-1209_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 122 --limit 50
```
