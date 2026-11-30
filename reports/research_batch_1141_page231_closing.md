# Batch 1141 — page 231 follow-up

All **46** printed entries in Boxes 373–374 have a saved individual follow-up
outcome. All had preliminary attempts before this batch, so first-attempt
coverage did not increase. These reviews are not equivalent to reviewing all
46 underlying personnel files.

- **Arthur Jibilian** was training as a Navy radioman when recruited. This
  is an immediate military affiliation, not a civilian job. See the
  [opening review](research_batch_1141_page231_opening.md).
- The [Denver Public Library roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=344),
  [Norwegian Operational Group roster](https://ossog.info/norway/norso_01.html)
  and [National Park Service history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  document earlier 99th Infantry Battalion service for **Knute Joa**
  and **Kai O. Johansen** (Company D) and **Torleif B. Johansen**
  (Headquarters Company). None is labeled an immediate transfer; individual
  orders have not been examined.
- The Army comparison had **13/19** exact field hits and **1/2** optional
  padded hits. Seven civilian occupation or status observations were
  accepted after comparing the names: **six qualified** and **one high**
  (Torleif Johansen's 1941 fireman category). None names an employer.
  A separate, unnumbered Gust Jevas record does not inherit the numbered
  Gust Jevas's foundry work. Fred J. Johansen does not inherit Fred J.
  Johanson's stock-clerk entry.
- Three protected-field conflicts were retained without Army roles.
  A postwar Skelly Oil award announcement for Starley Jinks is not
  evidence of a pre-OSS position. The published obituary of Gloria
  T. Lynch supplies a name-compatible Washington government work lead
  for Gloria T. Joehren, but no Washington agency, date, or OSS connection.
  The archival next actions for those cases identify the remaining evidence
  gaps.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Indexed rows linked to public entities | 23,978 of 23,978 |
| Active person entities | 23,933 |
| Entities with a saved non-planned research attempt | 21,472 (89.7171%) |
| Entities awaiting a first research attempt | 2,461 |
| Entities with a confirmed or high-confidence named employer | 668 (2.7911%) |
| Entities with broader confirmed or high-confidence affiliation evidence | 1,548 (6.4681%) |
| Entities assessed for archival review | 20,213 (84.4566%) |
| Entities in requires-archival-review status | 11,446 |
| Possible duplicate groups / entities with conflicts | 716 / 640 |
| Citation entries / unique source documents | 10,538 / 6,220 |

The database contains 2,099 confirmed, 6,428 high, 4,065 medium,
531 low, 509 conflicting and 5 unresolved **claims of all types**,
not employer counts. The three evidence bundles add **11** claims
(**5 high**, **6 medium**) and **43** citation links. A stratified
200-profile automated consistency audit passed; it does not replace
individual historical review.

## Resume

The private checkpoint is `batch1141-page231-closing.sqlite`. From a copy
of the page 231 opening checkpoint, replay these files:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page231-army_batch-1141_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1141_page231_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page231-closing_batch-1141_2026-11-30.json
```

Continue with printed page 232 and the separate queue of cases requiring
original personnel folders. No case was declared fully researched solely
because of a bulk search or exhausted online discovery.
