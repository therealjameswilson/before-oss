# Batch 1201: all active profiles have a first research attempt

The final **23** previously unstarted active profiles were the last
23 originals on [printed page 444](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=444).
This batch records **23** first reviews, **1** follow-up, **8** exact-field
candidate decisions (**5** accepted, **3** held), and **9** cited
affiliation or occupation claims (**3 high**, **6 qualified medium**).
Four previously adjudicated Army matches on the page were not changed.
All **46** original rows remain individually accessible: **25** require
archival review, **12** need identity review, **8** have occupation-only
findings, and **1** has a verified earlier named employer.

- **George Reginald Starr** worked for mining-machinery maker Mavor
  and Coulson in the 1930s, according to the [Royal British Legion](https://branches.britishlegion.org.uk/branches/brussels-branch/history/remembrance/lt-col-george-starr-dso-mc/)
  and [Mémoire Vive de la Résistance](https://mvr.asso.fr/starr/).
  His earlier coal mine is a worksite, not a verified corporate employer.
  The British Army grade and SOE identity match the Allied index entry;
  no formal OSS transfer is claimed. These are not oil-company roles.
- A [contemporary August 1940 notice](https://iiif.library.cmu.edu/file/OUT_1940_012_010_08091940/OUT_1940_012_010_08091940.pdf#page=5)
  reports that historian **Joshua Starr** moved from the research
  department of the American Jewish Congress to become executive
  secretary of the Conference on Jewish Relations. A 1943 publication
  credits his research assistance, but does not give his departure
  date. The historian is a probable, not independently corroborated,
  match to the indexed person. These dated earlier roles are qualified
  and excluded from default verified-employer analytics. Research study
  in Jerusalem is separately classified as student status.
- Two **Roger S. Starr** originals remain separate; the NARA guide's
  Roger Starr recording lacks a middle initial and cannot tell us which
  filing to use. No employer was transferred from a later biography.
  The Marion L. Starkey lead remains unassigned for a similar reason.

| Coverage measure | Working count |
| --- | ---: |
| Original rows linked to an active profile | 23,978 / 23,978 (100%) |
| Active profiles with a recorded non-planned attempt | 23,933 / 23,933 (100%) |
| At least one attempt records inspection of one or more sources | 22,641 / 23,933 |
| Verified named civilian employer | 749 / 23,933 (3.1296%) |
| Verified affiliation | 1,827 / 23,933 (7.6338%) |
| Assessed for archival follow-up | 22,713 / 23,933 (94.9024%) |

There are **23,941** stored identity rows, including **8** superseded
identities excluded from all coverage denominators. No original is
linked only to a superseded identity. The officer flags are **2,548**
commissioned, **7,764** noncommissioned and **13,621** indeterminate.
There are **717** possible duplicate groups and **730** conflict flags.
The database holds **12,342** claim citations across **7,536** unique
source documents. Claim counts are **2,113 confirmed**, **6,932 high**,
**4,622 medium**, **535 low**, **514 conflicting**, and **5 unresolved**.
These are all claim types, not counts of named employers.

The [coverage ledger](research_coverage.md) gives exact statuses:
**0** active profiles not started, **984** in progress, **282** with
candidate leads, **3,795** needing identity review, **258** needing date
review, and **11,939** requiring archival review. **362** are labelled
completed. A first attempt is not necessarily a source inspection or
terminal historical outcome. No physical file was examined in this
batch. Start the second pass with the **1,292** profiles that have no
attempt recording a source inspection: **981** in progress, **276**
candidate found, **27** in identity review, **6** with an existing
no-result disposition that needs protocol verification, and **2** in
conflict review. These are recorded evidence-depth indicators, not proof
that an unlogged source was never consulted. Do not change status labels
without checking the evidence and saved attempts. The six no-result
cases are on printed page 330, box 539. Their Batch 680 attempts contain
search and rejection notes but record no source inspections.

SQLite integrity and foreign keys passed. The [stratified profile
audit](profile_audit.md) passed all seven data-integrity checks on 200
profiles; this is not a 200-profile manual history audit. The index has
no sex or gender field, so the audit does not infer it from names.
The production build emitted **25,911** HTML pages. All **837** Python
tests and **81** browser checks passed, including **30** accessibility
checks. The public manifest, matching static profiles, internal links,
and protected-identifier scan passed. The link checker inventoried
**54,510** unique external URLs; it did not fetch them all.

## Resume

Use the private `research/backups/batch1201-page444-final.sqlite`
checkpoint or replay on a copy of the page 152 closeout:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page444-army_batch-1201_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1201_page444_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page444-closeout_batch-1201_2026-12-01.json
python3 -m oss_research --db CHECKPOINT coverage-report
```
