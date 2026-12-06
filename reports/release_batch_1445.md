# Batch 1445 public snapshot

This snapshot incorporates documentary reviews **1439–1445**,
covering **168** printed filings in Boxes 703–709 since the
[Batch 1438 release](release_batch_1438.md). It includes
[Bowden Sherrod's documented refining occupation](research_batch_1440_box704_closeout.md)
without assigning him an oil company, [Henry Shore's earlier RCA
Communications affiliation](research_batch_1443_box707_closeout.md),
and [Peter M. F. Sichel's corrected civilian sequence](research_batch_1445_box709_closeout.md).

| Measure | Batch 1438 | Batch 1445 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged attempt and source inspection | 23,930 | 23,930 |
| Confirmed/high named-employer profiles | 824 | 824 |
| Confirmed/high affiliation profiles | 2,244 | 2,248 |
| Primary archival-review profiles | 11,203 | 11,115 |

Verified named-employer coverage is **3.4434%** and verified
affiliation coverage is **9.3941%**. Index linkage, documented
attempts, first inspections and archival assessment each cover
**100%**. These measures do not imply a completed research
protocol or employer for every person. See the
[coverage report](research_coverage.md) for disaggregated totals.

## Verification

SQLite integrity, the automated 200-profile audit, static type
checking and all **1,596** Python tests passed. The browser
suite passed all **204** tests, including **30** axe checks
across phone, tablet and desktop. The Pages-base
build has **26,308** HTML files, including **26,307** directory
routes plus 404. No routes were lost from the Box 708 staging
build. All **23,930** profiles match the **26** public shards;
**11** legacy redirects and all internal links resolve. Link
checks inventoried **55,948** external URLs; this is not a live
check of every external source.

All **67** staged manifest assets (**207,005,048** bytes)
match; the independent identifier scan found **0** unexpected
matches in **26,380** artifacts. Manifest SHA-256:
`1a33d1c4e798f9c2ad3921e3f1f94122b85e12b54370f72f7f38dbdb535faef3`.

The permanent sharing link is the
[Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/).
The snapshot is independently verifiable after deployment with
`scripts/verify_deployed_release.py --ref RELEASE_COMMIT`.
