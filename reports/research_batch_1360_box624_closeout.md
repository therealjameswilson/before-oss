# Batch 1360: Box 624 documentary review

Reviewed **27** printed filings at **230/86/39/01**, comprising printed
p. **379**, rows **22–46**, and p. **380**, rows **1–2**. The
name/rank and box/notes regions were checked separately in rendered
crops. The notes **Ind. Arm** and **French** remain literal.

## Findings

- **Peppino Puleo:** The archived
  [Bari board report](https://web.archive.org/web/20211218150104id_/https://digitalcollections.hoover.org/internal/media/dispatcher/331531/full#page=2)
  of 22 May 1944, Hoover reference HIA-GOODFELLOW-4-A-9-4-4,
  matches the protected field on p. 380, row 1 only. The archived
  scan's date, sequence and career paragraphs were visually checked.
  It identifies him as a Detroit police patrolman before his
  **3 December 1942** Army induction. It says he was transferred
  directly to OSS after reporting to the induction center, and
  reported to OSS on **25 January 1943**. The Army is the immediate
  affiliation; Detroit police work is the last documented civilian
  employment before Army service. One year at Indiana State Teachers'
  College and earlier Rossiter High School remain education. His
  postwar police tenure does not negate the earlier documented
  police employment. The possible commission in the board report
  does not link the second protected field; row 2 remains separate
  and has no copied career claims.
- **Alexander L. Puccinelli:** Nevada Attorney General
  [opinion 150](https://epubs.nsla.nv.gov/statepubs/epubs/364899-1944.pdf#page=69)
  quotes Puccinelli's letter about his Army induction and Elko County
  district attorney role. The Army card is dated February 1943. The
  opinion describes the March 5 county action as filling a compulsory
  vacancy during military leave rather than accepting a voluntary
  resignation. The district attorney role is recorded as a last
  civilian government office; March 5 is not entered as the exact end
  of the term. A 1946 legal opinion corroborates his later return to
  the office, not an earlier OSS transfer.
- **Udom Puhpadhana:** The
  [October 1942 profile](https://archives.nd.edu/Scholastic/VOL_0077/VOL_0077_ISSUE_0003.pdf#page=5)
  identifies him as a Miami University student at the time. The
  unsupported end year was removed. It neither names the earlier
  schools nor shows that he worked his own way through college.
- **Other Army findings:** Twelve exact Army cards supported dated
  entries and broad coded categories; those codes do not name
  employers. Two returns disagree on identity, for George J. and
  Peter N. Pugliese. Neither was used to attribute dates or
  occupations. Five bounded comparisons returned no hit, including
  both Puleo variants in the Army bulk file. The latter does not
  outweigh the exact independent Hoover match to the first row.

## Checkpoint and QA

Added **31** claims (**2 confirmed**, **6 high**, **21 qualified
medium**, **2 identity disagreements**), **29** affiliations, and
**27** documented research attempts. Three existing claims were
revised in place. The bundle has **84** claim-to-source links, **79**
added to the database. Batch dispositions: **10** archival review,
**11** temporal review, **2** identity review, **2** documented earlier
employer/office results, **1** conflicting sources, and **1** retained
occupation-only disposition.

Working coverage is **23,978** index rows linked to **23,932** active
profiles, all with a documented source inspection and archival
assessment; **805 (3.3637%)** have verified employment or
self-employment, **2,095 (8.7540%)** have a verified affiliation, and
**12,082** retain requires-archival-review status. The database
records **15,223** citations to **8,920** distinct documents. See the
[coverage report](research_coverage.md) for all status and confidence
counts. Inspection is not completed historical research.

SQLite integrity and foreign keys passed on the closed checkpoint
before and after re-import. Re-import did not duplicate evidence.
Printed fields, row-to-person mappings, and review flags were
unchanged. The first Puleo filing's resolution annotation was
promoted. Public data checks distinguished the earlier job, Army
affiliation and both identities. All seven
[200-profile audit checks](profile_audit.md) passed. The checkout
passed **1,245** tests; the private fixture passed separately.
The Batch 1341 public site was not rebuilt or redeployed in this
research checkpoint.

Resume from `batch1360-box624-recheck.sqlite`, or reproduce the
import into a private copy of the Box 623 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box624-closeout_batch-1360_2026-12-05.json
```

To regenerate the bundle, supply the reviewed scan privately with
`--puleo-report`. The generator checks its SHA-256 and compares the
printed protected field in memory without persisting the full
identifier.

Next: **Box 625**, **29** filings. It includes a noncontiguous entry at
printed p. **371**, row **36**, as well as p. **380**, rows **3–30**.
