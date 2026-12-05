# Batch 1341 public snapshot

Generated from the closed private checkpoint following the
[Box 605 documentary review](research_batch_1341_box605_closeout.md).
The site build uses reviewed public exports and needs neither the
private database nor an API key.

| Measure | Batch 1320 | Batch 1341 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active profiles | 23,933 | 23,932 |
| Profiles with documented source inspections | 23,933 | 23,932 |
| Profiles with verified employers or self-employment | 798 | 800 |
| Profiles with verified affiliations | 2,036 | 2,055 |
| Profiles in archival-review status | 12,436 | 12,266 |
| Public claims, including qualified or conflicting evidence | 15,113 | 15,498 |

A documented inspection is not a completed pre-OSS history. The employer
count also differs from the number of people with a military, educational,
or other verified affiliation. The underlying printed rows are unchanged.

The artifact verifier matched **67 public assets** and **189,267,279
bytes** to the manifest. The manifest SHA-256 is
`057a443548ec4e49cae2eef75c542c4166fa2f6acd5563ed72e513b4adb2474a`.
The export privacy scan found no unexpected full service identifiers.
The checked-in browser tests pin the exact coverage totals and check
the separate histories of Guido Pignatelli, Edward Pilert, and the two
William H. Pietsch filings.

The local build rendered **26,092 pages**. The route check matched all
**23,932** profiles and **9** redirects; all internal links resolved.
The built site had **zero** unexpected full-identifier matches over
**26,164** scanned artifacts. The **78** release browser checks passed
on desktop, phone, and tablet, including **30** automated accessibility
checks. Python unittest ran **1,152** tests: **1,151 passed**, and the
source-database fixture test was skipped in the clean checkout and then
passed separately against the reviewed checkpoint.

The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/47521927882)
succeeded on December 5, 2026. The
[deployed snapshot commit](https://github.com/therealjameswilson/before-oss/commit/8afcd8ec173d892660257aa985a3fda07f2a2ae7)
was independently checked against the live HTTPS site. The manifest
and all **67** assets matched; all **8** core routes, **75** source
register pages, and **92** profile routes across printed pages 369–370
responded with the expected content.

To reproduce the package from an approved, closed checkpoint, run
`scripts/stage_public_snapshot.py` into an empty directory, then use
`scripts/verify_deployed_release.py` and `scripts/audit_public_identifiers.py`
on the generated exports before building or publishing.
