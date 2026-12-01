# Batch 1264 public release

This snapshot is built from the SQLite checkpoint that records the
[last first inspections](research_batch_1264_page303_first_inspection.md).
The public homepage and analysis now display a separate, log-derived
source-inspection count. The presentation and methodology distinguish
first inspection, archival assessment, and a completed research protocol.

| Public measure | Snapshot |
| --- | ---: |
| Printed index rows | 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,933 |
| Profiles with a documented first inspection | 23,933 |
| Default verified-employment count | 781 |
| Default verified-affiliation count | 1,950 |
| Profiles assessed for archival follow-up | 23,933 |

The earlier published snapshot had **23,010** inspected profiles, **758**
with verified named employment or self-employment and **1,858** with a
verified affiliation. The updated data contain **923** more first
inspections and **23** more profiles in the default employment count.
The increase does not imply a completed history for each person. The
directory's reviewed oil-company category remains distinct from general
employer search.

Local preflight passed: **863** Python tests, **25** Astro files checked
without diagnostics, TypeScript test checks, the **200-profile** audit,
and a boundary-aware identifier scan with zero unexpected matches.
All **67** manifest assets matched across **179,653,991** bytes.
Manifest SHA-256:
`3a8e96f00870d888d3f9910e4e576a463492d23d32d7f38404902e62b7f6c0ef`.
GitHub Pages builds from these reviewed public data; the private database
is not uploaded to the site.

[GitHub Pages deployment 46752994431](https://github.com/therealjameswilson/before-oss/actions/runs/46752994431)
succeeded for commit `06ac956ea13355c8f845d6a99c2e804e510498ae`. The hosted build passed
manifest, full profile-route, and internal-link checks. A separate HTTPS
check matched all 67 manifest assets, all eight core routes (including
[Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/)),
69 source-register routes, and 137 distinct direct profile URLs across
source pages 148, 149, and 303. The live homepage shows the new
23,933 first-inspection and 781 employment figures.

The initial [test run](https://github.com/therealjameswilson/before-oss/actions/runs/46752994517)
found an ambiguous browser-test locator: the McCabe conflict explanation
appears in both the evidence summary and individual claim details. The
test now targets the named evidence summary; this does not change the
profile or release data.

The [corrected test run](https://github.com/therealjameswilson/before-oss/actions/runs/46753857665)
passed the full bounded release and accessibility suites, all 980
historical research tests, and the public identifier audit. The exact
same public snapshot was also verified in a live browser at desktop,
phone, and tablet sizes for both the conflict note and Oil Companies.
