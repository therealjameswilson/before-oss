# Batch 1145 — page 235 closing review

All **46** printed rows on page 235 have a first case review, with
**46** distinct public profiles. Boxes **379–381** are preserved as
indexed. This documents first outcomes, not the completion of every
source-check protocol or examination of the original folders.

- The [opening checkpoint](research_batch_1145_page235_opening.md)
  recorded five dated Army observations without inventing named
  employers. The [documentary and pathway review](research_batch_1145_page235_documentary.md)
  records immediate government (Betty L. Johnstone) and military
  (Geoffrey M. Jones) assignments, earlier jobs (Frank H. and George E.
  Jonas), and separate student and nonprofit affiliations.
- The [1945 local paper](https://newspapers.swco.ttu.edu/bitstreams/f286a0ec-9200-4c89-bbe6-4c20aeda58e6/download)
  and [division roster](https://texasmilitaryforcesmuseum.org/wp-content/uploads/2016/09/36thID-roster-part-1.pdf#page=6)
  support the ordnance lead for Barney B. Jones. Neither ties him to
  the protected indexed field or establishes the sequence before OSS.
  The Duke roster lead likewise remains separate. No assignment was
  published for the indexed Barney Jones.
- The two East Orange directories identify an Edward C. Jones at
  Crocker-Wheeler Electric, and the Urbana directory names a Clarence F.
  Jones as a cook. Without a second independent identifying link, those
  roles were not attributed to the two OSS profiles. The 1942 Post War
  World Council enclosure names Harold J. Jonas without naming a job;
  the Rochester directory clerk was entered under a different surname.
- Of the final **29** reviews, **24** need identity review and **five**
  need archival examination. For the whole page, the resulting statuses
  are **31** identity review, **five** archival review, **four**
  occupation or status only, **three** temporal review, **two**
  documented earlier employers, and **one** conflict. The closing
  tranche adds no public claims. Across the complete batch there are
  **14 high** and **three medium** new claims.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Index rows linked to person entities | 23,978 of 23,978 |
| Active person entities | 23,933 |
| Entities with a saved non-planned research attempt | 21,653 (90.4734%) |
| Entities awaiting a first research attempt | 2,280 |
| Entities with a verified named employer | 671 (2.8037%) |
| Entities with broader verified affiliation evidence | 1,559 (6.5140%) |
| Entities assessed for archival review | 20,388 (85.1878%) |
| Entities in requires-archival-review status | 11,463 |
| Possible duplicate groups / people with conflicts | 716 / 645 |
| Citation entries / unique source documents | 10,638 / 6,287 |

Across all claim types, the database contains **2,099 confirmed**,
**6,449 high**, **4,071 medium**, **531 low**, **509 conflicting**
and **5 unresolved** claims. This is not an employer count. The
stratified automated 200-profile consistency audit passed. It does
not independently recheck each historical citation or infer gender
where the source index supplies none.

SQLite integrity and foreign-key checks passed. The refreshed private
exports have **37,142** research-attempt rows and **23,454** individual
rows in the pull list. The pull list is a work queue, not a measure of
completed original-file examinations. See the [release QA](link_check.md)
and [browser checks](accessibility.md).

## Resume

The private checkpoint is `batch1145-page235-closing.sqlite`.
From a copy of the `batch1145-page235-pathway.sqlite`
[documentary checkpoint](research_batch_1145_page235_documentary.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page235-closing_batch-1145_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```

The initial review queue continues on printed page 236. Open earlier
cases stay in their archival, chronology, and identity review queues.
