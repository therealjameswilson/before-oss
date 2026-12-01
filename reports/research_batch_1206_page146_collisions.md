# Batch 1206 opening: mixed Army-field matches on page 146

**William W. Firman** and one **James Fischer** original each retrieve
two records from the pinned Army file: one literal name agreement and
one substantively different name. Neither justifies an affiliation,
date, or coded occupation. On each original the matching-name
candidate is held and the unrelated name is rejected. A second
**James Fischer** original has its own no-hit field comparison and
remains in identity review. Keep the two dossiers explicitly separate.

This checkpoint adds **3** direct source inspections, **2** conflict
dispositions, **1** identity-review disposition, and **4** candidate
decisions; no employer claim or institution was created. All three
have an archival follow-up assessment. **1,219** profiles lack a
recorded inspection, including **42** on page 146. The working totals
are **22,714** profiles with an inspection and **22,780** assessed for
archival follow-up. First-attempt, named-employer and verified
affiliation counts are unchanged. The Batch 1205 release does not
include this checkpoint.

Working status totals change to **924** in progress, **3,833**
identity review and **652** conflicting sources. Other dispositions
and claim grades are unchanged from the closeout. The database records
**735** conflict flags, **12,393** citation links, and **7,567** source
documents. SQLite integrity and all **852** Python tests passed.

**Ross Lee Finney** already had documented Smith College teaching
and separate Mount Holyoke and Hartt appointments in the working
database. Do not replace that review or count it as another new one.
The next page 146 batch can review the 14 remaining exact hit
originals separately from the two exceptions adjudicated here.

Use private `research/backups/batch1206-page146-collisions.sqlite`
or replay on a copy of the Batch 1205 checkout's database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page146-collisions_batch-1206_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1206_page146_collisions.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 146 --limit 50
```
