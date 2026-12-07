# Batch 1473 public snapshot

This cumulative release updates **204** printed filings from
Boxes 731–737. See the individual
[731](research_batch_1467_box731_closeout.md),
[732](research_batch_1468_box732_closeout.md),
[733](research_batch_1469_box733_closeout.md),
[734](research_batch_1470_box734_closeout.md),
[735](research_batch_1471_box735_closeout.md),
[736](research_batch_1472_box736_closeout.md), and
[737](research_batch_1473_box737_closeout.md) documentary audits.

| Measure | Batch 1466 | Batch 1473 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged source inspection | 23,930 | 23,930 |
| Verified employment or self-employment profiles | 827 | 829 |
| Verified affiliation profiles | 2,278 | 2,294 |
| Primarily awaiting archival review | 10,793 | 10,719 |

A logged source inspection is not a completed research protocol.
Archival assessment is not original-file examination. The
[research coverage report](research_coverage.md) separates these
measures and gives the confidence and status distributions.

## Release checks

SQLite integrity, the independent replay comparison, the
200-profile structural audit, and **1,731** Python tests passed.
The final browser suite passed **180** checks across desktop,
phone, and tablet after three stale occupation-label assertions
were corrected and rerun. This includes all seven release boxes,
the analysis and directory tests, and **30** accessibility checks.

Type checking and the static build passed. All **23,930** direct
profiles match **26** shards; **11** legacy profile routes resolve.
All internal links resolve in **26,349** HTML files. The checker
inventoried **56,083** external URLs, not an exhaustive live
historical-source check.

The **67** listed public assets total **210,686,705** bytes.
Manifest SHA-256:
`d93a1f871fd02d19204b3d44cf0a0af0b70e3cadb5e03aa928974878f492dfee`.
The independent service-identifier audit found no unexpected
matches in **26,421** public artifacts. A second production build
matched the first byte for byte, including the existing social
preview image.

## Publication

The [successful GitHub Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/47730604812)
deployed [commit `79e6909`](https://github.com/therealjameswilson/before-oss/commit/79e6909c18e8681c7d69682a4f9d7a03a0214696).
Independent public HTTPS checks matched the manifest, all **67**
assets, **242** direct profiles, **11** former profile redirects,
**8** core routes, and **89** source-register pages. The sample
includes the seven release bundles and every indexed row on
printed pp. 443–444. Direct requests also verified the new
[Stante page](https://therealjameswilson.github.io/before-oss/people/306b7120-8734-5789-ab8a-0190a97d996f/)
and the unchanged, shareable
[Oil Companies link](https://therealjameswilson.github.io/before-oss/oil-companies/).
