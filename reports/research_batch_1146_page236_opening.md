# Batch 1146 — page 236 opening checkpoint

The official PDF shows **46** printed rows on page 236 in Boxes
**381–383**. All retain separate source records. The bounded comparison
found **16/20** exact eight-digit Army hits and **0/2** optional padded
hits; two of the exact hits have substantive name disagreements and
await separate review. A hit is not by itself an accepted match.

- **Leander P. Jones:** The unusual initialed name and protected field
  agree across the index and the official Army record. The January 27,
  1941 entry records sales clerk (code 1-70, physical codebook p. 171).
  It names no employer and gives no exact job start or evidence of the
  last civilian role or immediate assignment.
- **James H. Jones** and **John A. Jones:** The October 17, 1945 and
  February 11, 1946 Army observations follow the October 1, 1945
  abolition of OSS. No evidence in these records dates their civilian
  categories to before OSS. Their common-name identities and earlier
  histories remain open.
- The two numbered **John H. Jones** rows in Box 381 remain separate.
  Their independently matched exact fields point to different Army
  dates and occupational codes, neither of which is attributed to an
  unverified identity. Release QA corrected an earlier note: the
  unnumbered row in Box 382 reads **Robert H. Jones**, not John.
  The two original decision rationales are retained as version 1;
  the version 2 rationales supersede them without changing the holds.
- **Milo G. Jonovich:** A 1917 Alaska railroad contract notice and an
  indexed 1942 Nevada worksite record each lack the printed middle
  initial and a bridge to the OSS file. The two leads remain separate;
  neither is attributed to this profile.

The working checkpoint has **21,659/23,933 (90.4985%)** people with a
saved non-planned research attempt; **2,274** still await a first one.
There are **671** with verified named employers, **1,560** with broader
verified affiliation evidence, **20,392** assessed for archival
follow-up, and **11,463** in `requires_archival_review`. The new
occupation adds one high-confidence claim and three citation links.
SQLite integrity and foreign-key checks passed, and the decision
replay skipped all five existing decision rows. This checkpoint has
not changed the deployed site.

Continue from the private `batch1146-page236-opening.sqlite` snapshot
or replay into a copy of `batch1145-page235-closing.sqlite`:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page236-opening_batch-1146_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1146_page236_opening.csv
```

The first-review queue has **40** names left on printed page 236.
