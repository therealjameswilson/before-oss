# Batch 1300 public snapshot

This snapshot was generated from the private Batch 1300 SQLite
checkpoint after the [Box 564 review](research_batch_1300_box564_recheck.md).
It supersedes the [Batch 1281 release](release_batch_1281.md).
No private database is needed at build or runtime.

| Measure | Batch 1281 | Batch 1300 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active people | 23,933 | 23,933 |
| Profiles with a documented source inspection | 23,933 | 23,933 |
| Verified employment or self-employment | 788 | 791 |
| Verified affiliation | 1,968 | 1,996 |
| Flagged for archival review | 12,352 | 12,489 |
| Public claims, including qualified or conflicting evidence | 14,660 | 14,826 |

The new findings include Henry Ringling North's last documented
civilian employer and Leroi G. Nottoli's immediately preceding
military assignment. Earlier roles, employer confidence, and
unknown transfer dates remain separate.

## Export checks

- 67 public assets, 182,401,960 bytes, all matching the manifest.
- SHA-256 of public manifest:
  `d0d16d58bdfea811dc3010958c7f1e764eb36897aed6bf2ca9e9dd2f190e4dec`.
- 23,933 compiled profiles checked for unmasked indexed reference
  fields; none exposed. The exporter's forbidden-field checks
  also passed.
- All seven checks in the stratified audit of 200 profiles passed.
- Both North and Nottoli's direct profile projections were
  checked in the generated data. Nottoli's immediate relationship
  is military, not civilian employment.
- 966 Python tests passed in the research checkout.

## Deployment

[GitHub Pages run 47039748942](https://github.com/therealjameswilson/before-oss/actions/runs/47039748942)
deployed snapshot commit `8346de8710f1ff0182e69167a050a6a9f4e759a1`.
Independent HTTPS verification matched all 67 public assets
and checked all eight core routes, 71 source-register pages,
and all 46 direct profiles on printed page 345.

The [North profile](https://therealjameswilson.github.io/before-oss/people/16415eb2-bb53-592d-9476-1aea8bcf76f7/),
[Nottoli profile](https://therealjameswilson.github.io/before-oss/people/f1caaad5-1498-59a3-beb9-8bc0234e686f/),
and [Oil Companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
were included in that verification. The historical Batch 1281
browser test intentionally pinned the earlier totals. The new
Batch 1300 spec checks this release's exact counts and both new profiles.
The [second Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/47040235996)
also succeeded, with the same data. The
[corrected test run](https://github.com/therealjameswilson/before-oss/actions/runs/47040236062)
passed the static production build, browser and accessibility suite,
historical research tests, and full public identifier-redaction audit.

## Resume research

Resume the single-log audit at **Box 565, PDF page 345, printed row 39**.
There are **184** negative-protocol dispositions with only one
nonplanned attempt. The published 100% attempt coverage is not a
claim that those individual reviews are finished. Only **8** original
personnel-file reviews have been logged.
