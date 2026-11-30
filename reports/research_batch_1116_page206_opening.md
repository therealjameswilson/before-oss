# Batch 1116 — page 206 opening checkpoint

Two first reviews are saved for Box 331. Neither names a verified
civilian employer or establishes an immediate transfer.

- **Gordon W. Hewes (row 18):** the [Berkeley manuscript list](https://hearstmuseum.berkeley.edu/wp-content/uploads/Museum-Manuscripts.pdf)
  identifies his 1938 field notes, and [his 1942 article](https://www.waterboards.ca.gov/water_issues/programs/tmdl/records/region_1/2003/ref1147.pdf)
  gives his university affiliation and describes 1940 field research.
  These are research observations, not proof of a salaried appointment.
  A [1957 contributor profile](https://wkbpic.com/wkbx/SA/1957/1957-02-01.pdf)
  names wartime mapping for the U.S. Board on Geographic Names and OSS,
  without establishing which was first or who employed him. The
  [NARA guide](https://www.archives.gov/research/guide-fed-records/groups/324.html)
  distinguishes the wartime board from the reorganized 1947 body.
- **Rudolph A. Heurich (row 13):** the [War Department order](https://www.6thinfantry.com/wp-content/uploads/2020/06/medal-of-honor-awards-posthumously-WWII_Part1.pdf)
  corroborates the exact name and grade. The listed dates are the
  award period, not an enlistment date or prior assignment. The
  shorter identifier was not accepted as a match. No brewing
  employer follows from the surname.

The Army bulk file has **20** previously checkpointed page 206
candidates; the provenance-verified rerun added none. Only Hewes's
candidate was accepted in this checkpoint. **44** page 206 first
reviews remain.

Working coverage is **23,978/23,978** linked source rows,
**20,392/23,934 (85.2010%)** people with attempts, **637 (2.6615%)**
with a verified named employer, **1,447 (6.0458%)** with a verified
affiliation, and **19,156 (80.0368%)** assessed for archival follow-up.
**3,542** first reviews remain. **9,802** citations reference **5,713**
source documents. This checkpoint is not part of Batch 1115's published
snapshot. Resume from the protected `batch1116-page206-opening.sqlite`
backup and the unreviewed Army candidates.

SQLite integrity and foreign-key checks and all **537** Python tests
passed. Among stored claims linked to named employment (excluding
self-employment and unnamed occupations), the counts are **76 confirmed**,
**767 high**, **282 medium**, **2 low**, **1 conflicting**, and **0
unresolved**. These are claims, not unique people or published totals.
See [research coverage](research_coverage.md) for individual status counts.

To replay the checkpoint from Batch 1115, use:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page206-opening_batch-1116_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1116_page206_opening.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
