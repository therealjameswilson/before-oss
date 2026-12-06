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

The [Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47706414094)
deployed [commit `9a8a334`](https://github.com/therealjameswilson/before-oss/commit/9a8a334326e23d0992d59dc9a79240c6491e725e).
Independent HTTPS verification matched all **67** data assets,
**241** direct profiles, **11** redirects, **8** core routes and
**88** source-register pages. The sample includes all seven release
bundles and all **230** source rows on printed pp. 431–435.

The [Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
retains the cited Humble Oil and Refining Company entry without adding
an unnamed industrial occupation. Direct checks confirmed the separate
reserve and student records on [James B Smith's profile](https://therealjameswilson.github.io/before-oss/people/4479d86b-9fc9-5d99-84b1-07765318f69a/)
and the unresolved surname on [Jesse L Smith's profile](https://therealjameswilson.github.io/before-oss/people/c11f411d-69ee-530b-9aba-fccd1e1bd4bf/).
