# Batch 1480 public snapshot

This cumulative release updates **165** printed filings from Boxes
738–744. See the documentary audits for
[738](research_batch_1474_box738_closeout.md),
[739](research_batch_1475_box739_closeout.md),
[740](research_batch_1476_box740_closeout.md),
[741](research_batch_1477_box741_closeout.md),
[742](research_batch_1478_box742_closeout.md),
[743](research_batch_1479_box743_closeout.md), and
[744](research_batch_1480_box744_closeout.md).

| Measure | Batch 1473 | Batch 1480 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged source inspection | 23,930 | 23,930 |
| Verified employment or self-employment profiles | 829 | 831 |
| Verified affiliation profiles | 2,294 | 2,300 |
| Principally awaiting archival review | 10,719 | 10,688 |

A logged source inspection is not a completed research protocol, and
archival assessment is not original-file examination. The
[coverage report](research_coverage.md) gives exact claim-confidence
and disposition totals.

## Release checks

SQLite integrity, foreign keys, independent replay, and the
200-profile structural audit passed. The newest evidence regenerated
byte for byte. All **1,764** Python tests and **156** targeted
browser checks passed, including **30** axe accessibility checks
and the Oil Companies, directory, analysis, and downloads flows.

The production build contains **26,357** HTML files. All internal
links resolve. The check inventoried **56,118** external URLs for
separate verification; it did not re-fetch every historical source.
All **23,930** profiles match **26** shards and **11** legacy
profile redirects.

The **67** listed assets total **211,280,771** bytes.
Manifest SHA-256:
`05d0e4be61f26b4bbace91d79d6c255be7997e84acf5b19538e37f505f8c6c59`.
The service-number audit found no unexpected matches in **26,429**
public artifacts. A second production build matched byte for byte,
including the existing social preview image.

## Publication

The [successful Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/47743152179)
deployed [commit `17e7311`](https://github.com/therealjameswilson/before-oss/commit/17e7311a4cc0ef9a45cfcff8cb262d9203b5dc78).
Independent public HTTPS checks matched the exact manifest, all
**67** listed assets, **181** direct profiles, **11** legacy
redirects, **8** core routes, and **89** source-register pages.
The profile sample comprises all seven released evidence cohorts
plus the **46** printed rows on each of pp. **445–447**.

The [live home](https://therealjameswilson.github.io/before-oss/)
and [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
are available at their existing URLs. The live coverage counters
matched the audited release. The separate
[GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47743152240)
is tracked independently of the deployment and the local checks above.
