# Batch 1459 public snapshot

This cumulative release covers **164** filings in Boxes 717–723.
It includes [George Skouras's earlier studio work](research_batch_1453_box717_closeout.md),
[Tokutaro Slocum's service and civilian affiliations](research_batch_1454_box718_closeout.md),
[Peter Sluiter's market and Army chronology](research_batch_1455_box719_closeout.md),
[Jane Smiley's teaching](research_batch_1456_box720_closeout.md),
[Bradish Smith's cadetship and Infantry commission](research_batch_1457_box721_closeout.md),
and the distinct [Everett](research_batch_1458_box722_closeout.md) and
[Howard Smith filings](research_batch_1459_box723_closeout.md).

| Measure | Batch 1452 | Batch 1459 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged source inspection | 23,930 | 23,930 |
| Verified named-employer profiles | 826 | 827 |
| Verified affiliation profiles | 2,255 | 2,263 |
| Primary archival-review profiles | 10,984 | 10,888 |

Verified named-employer coverage is **3.4559%** and verified
affiliation coverage is **9.4567%**. A logged inspection and an archival
assessment are not a completed research protocol. See the
[coverage report](research_coverage.md) for statuses and definitions.

## Release checks

SQLite integrity, foreign keys, the 200-profile audit, static
type checking, and **1,666** Python tests passed. **126** browser
checks passed across desktop, phone and tablet, including the five
Box 723 regressions at each width. All **23,930**
direct profiles match **26** shards and **11** stable former profile
routes. All internal links resolve across **26,326** HTML files
(26,325 routes plus 404), with no routes lost from the prior build.
The link check inventoried 56,030 external URLs; it did not fetch
them all. The independent protected-identifier audit detected no
unexpected matches across **26,398** build artifacts.

The release manifest enumerates **67** data assets totalling
**209,340,758** bytes. Manifest SHA-256:
`5e708ba13505f6da0975c19849da20291114a567194b7c70828c9d67ff432477`.

## Deployment

This report identifies the exact staged snapshot. Check the
[Pages workflow](https://github.com/therealjameswilson/before-oss/actions/workflows/deploy-pages.yml)
and independently compare the live manifest before treating it as deployed.
