# Batch 1174: page 264 closeout

All **46** printed entries on [page 264](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=264)
have individual outcomes. **44** received first reviews; Christian Lambertsen
and Jacqueline Landry already had outcomes. This batch adds **14** cited
claims: **5 high** and **9 medium**. The
[opening checkpoint](research_batch_1174_page264_opening.md) is superseded.

## Findings and limits

- **Hans H. Landsberg** worked on economic research at the **National
  Bureau of Economic Research**. Its own publication record and
  [Resources for the Future's career profile](https://www.resources.org/archives/catching-up-with-hans-landsberg/)
  corroborate the work. His London School of Economics and Columbia
  University degrees are separate educational affiliations. Neither the
  endpoint of his National Bureau employment nor the date of his first
  OSS assignment is established. The unnumbered **Hans H. Landesberg**
  entry remains a separate person record for review, without any of these
  claims assigned to it.
- **Charlotte S. Landry** has an Army record dated December 16, 1942,
  with a civilian stenography or typing category. The protected WAAC
  field was used as printed, not reconstructed. This does not identify
  an employer, a specific civilian job title or an OSS start date.
- **Earl W. Lambert** and **Elmo J. Lambert** have respectively motor
  vehicle repair and sales categories dated before OSS formation. Later
  Army observations for **Thomas P. Lambe** and seven others do not
  establish that the civilian category immediately preceded OSS.
  The student category does not name a school or prove enrollment.
- The exact Army batch returned three unrelated names and a possible
  punctuation/spelling variant. No earlier work or dates were transferred.
  The [Library of Congress finding aid](https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms009310/ms009310.pdf#page=8)
  lists a letter under **Mary Louise Lamme**, not corroboration of a
  particular office or her link to the indexed lieutenant. A Rochester
  directory result for **Martha H. Lampson** joined text from different
  entries; its purchasing-agent job is not assigned to her.

Page dispositions: **1 verified employer**, **1 documented earlier
employer**, **11 occupation-only**, **3 conflicts**, **21 identity
referrals**, and **9 archival referrals**. Paper personnel files were
not inspected in this batch.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a recorded attempt | 22,830 (95.3913%) |
| Profiles with a verified named employer | 719 (3.0042%) |
| Profiles with a verified affiliation | 1,732 (7.2369%) |
| Profiles assessed for archival follow-up | 21,618 (90.3272%) |
| Profiles without a recorded attempt | 1,103 |
| Profiles with archival-review disposition | 11,749 |
| Citations / unique documents | 11,662 / 7,028 |

Whole-database claims: **2,105 confirmed**, **6,764 high**, **4,413 medium**,
**535 low**, **513 conflicting** and **5 unresolved**. Full disposition and
personnel counts are in the [coverage report](research_coverage.md).

## Resume

Use the SQLite-validated private backup
`research/backups/batch1174-page264-release.sqlite` in the active private
workspace. From a copy of the page 264 opening database:

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --source-page 264 --file PINNED_ARMY_ZIP --include-waac-prefix
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page264-army_batch-1174_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1174_page264_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page264-closeout_batch-1174_2026-11-30.json
```

Continue with page 265. The open identity, dates and physical-file reviews
remain distinct from the profiles that have no first attempt.
