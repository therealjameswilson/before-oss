# Batch 1300 public snapshot

This snapshot was generated from the private Batch 1300 SQLite
checkpoint after the [Box 564 review](research_batch_1300_box564_recheck.md).
It supersedes the Batch 1281 data on the website when Pages
successfully deploys this commit. No private database is needed
at build or runtime.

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

The live landing page, manifest, and direct profile checks are
performed separately after the Pages workflow publishes the build.
