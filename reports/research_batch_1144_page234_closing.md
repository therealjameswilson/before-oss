# Batch 1144 — page 234 review

All **46** printed rows on page 234 have individual outcomes, across
**45** public profiles. **44** people received a first review in this
batch. Ruby I. Johnson had earlier preliminary attempts; her signed
middle name and appointment remain unverified. These outcomes are
not a claim to have inspected all original personnel folders.

- **Glen I. Johnston** has a supported general office clerk
  observation from December 1941, without a named employer or job
  start. **Quentin C. Johnson** has a qualified student observation
  from November 1942, without a named school or an established
  relationship to OSS entry. See the
  [opening checkpoint](research_batch_1144_page234_opening.md).
- The bounded Army comparison returned **16/21** exact printed-row
  hits and **0/2** optional padded matches. Two exact links were
  accepted, two were conflicts and **12** were held. None of four
  optional restored-prefix comparisons qualified. The 509th roster
  describes a differently identified William W. Johnson and was
  not attached to the indexed person.
- The two **Robert H. Johnson** rows remain visible on one profile.
  They have the same exact indexed name and field, but only one
  prints Private. No outside match or prior occupation was established.
  The separate Robert D. Johnson and William Johnson cases retain
  their conflicting Army field evidence without borrowed occupations.
- The San Francisco directories for **1944** and **1945** name
  **Reynold C. Johnson** with Transport Motor Co. The checked 1940
  entry names only the company. Connection to the specific OSS file
  and the timing and nature of his business relationship remain open.
  The **Vernon A. Johnson** Bataan and **Owen Johnson** literary
  material remain namesake leads, with no transferred employer.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Index rows linked to person entities | 23,978 of 23,978 |
| Active person entities | 23,933 |
| Entities with a saved non-planned research attempt | 21,607 (90.2812%) |
| Entities awaiting a first research attempt | 2,326 |
| Entities with a verified named employer | 669 (2.7953%) |
| Entities with broader verified affiliation evidence | 1,553 (6.4889%) |
| Entities assessed for archival review | 20,342 (84.9956%) |
| Entities in requires-archival-review status | 11,458 |
| Possible duplicate groups / people with conflicts | 716 / 644 |
| Citation entries / unique source documents | 10,593 / 6,253 |

The batch adds **two** claims (**one high**, **one medium**) and
**eight** claim-to-source links. Across all claim types the database
contains **2,099 confirmed**, **6,435 high**, **4,068 medium**,
**531 low**, **509 conflicting** and **5 unresolved** claims. This is
not an employer count. The stratified 200-profile automated
consistency audit passed.

## Resume

The private checkpoint is `batch1144-page234-closing.sqlite`.
To replay from the [opening checkpoint](research_batch_1144_page234_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page234-army_batch-1144_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1144_page234_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page234-closing_batch-1144_2026-11-30.json
```

The first-review queue continues on printed page 235. Earlier
holds remain in the archival and identity review queues.
