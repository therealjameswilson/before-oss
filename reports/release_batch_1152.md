# Batch 1152 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `3151528f9557b641688f5d9f81c3b4bd5a1a15f3`. The
[GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46472859718)
succeeded. Independent live checks matched **67** public assets
(**164,792,345** bytes), **8** core routes, **60** source-register pages,
and all **46** page 242 profiles. The manifest SHA-256 is
`89a58216925f7a8317477baf7efe94001367f09f3a54b87186ca07512bbb906b`.
The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
shows **17** people.

| Measure | Published total |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 (100%) |
| Active profiles | 23,933 |
| People with saved research attempts | 21,925 (91.6099%) |
| People with verified named employers | 683 (2.8538%) |
| People with broader verified affiliations | 1,599 (6.6812%) |
| Profiles assessed for archival follow-up | 20,682 (86.4162%) |
| Profiles assigned to archival review as research status | 11,520 |
| People awaiting first review | 2,008 |

All **650** local Python tests and the automated **200-profile**
audit passed. The [hosted suite](https://github.com/therealjameswilson/before-oss/actions/runs/46472859566)
passed **87** browser checks (including **30** accessibility checks)
and **800** historical-batch tests. The production build emitted
**25,708** HTML pages with no broken internal links; **53,827** distinct
external URLs were inventoried, not exhaustively live-checked. The
public identifier audit scanned **25,780** built files with no
unexpected full-field matches.

See the [page 242 closeout](research_batch_1152_page242_closing.md)
for evidence decisions and the remaining archival questions.
