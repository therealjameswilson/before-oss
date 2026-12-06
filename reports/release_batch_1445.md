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

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47650529902)
deployed [commit `7aa0aea`](https://github.com/therealjameswilson/before-oss/commit/7aa0aea3f0a18e7984b2ae0a5b6b714d992d089d).
Independent HTTPS verification matched all **67** committed assets,
**8** core routes, **86** source-register pages, **241** direct profiles
and **11** legacy redirects. It checked **230** printed rows from
pp. 423–427 and direct URLs for the review bundles from Boxes 703–709.
The live [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
still includes Humble Oil; the [live Sichel profile](https://therealjameswilson.github.io/before-oss/people/a2d66764-90d0-5d8d-8102-30c2e0b03ba1/)
shows the unnamed shoe-wholesaler job separately from the Bordeaux
apprenticeship and the Army Medical Corps assignment.

The separate [Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47650529798)
passed for that release commit.

## Occupational code correction

The first release misread Bruce E Sibley's civilian grouping as
aircraft construction. The [official codebook, image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
places the code under semiskilled automobile manufacturing.
This correction does not identify a named employer or change any
coverage total. The corrected snapshot preserves every route. All
**1,597** Python tests and **12** focused browser tests passed,
with **0** unexpected identifier matches in **26,380** artifacts.
The corrected manifest lists **67** assets (**207,005,214** bytes)
with SHA-256
`297f8d575c52d27a6443bdc3aa95426d8594b426ed776c401c774deb64ca7125`.

The [correction workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47651191264)
deployed [commit `fec3456`](https://github.com/therealjameswilson/before-oss/commit/fec345663bd0b059c9da094e23f87c2863fe53f9).
The independent HTTPS recheck matched the corrected manifest,
all **67** assets, the same **241** direct profiles, **11** redirects,
**86** source-register pages and **8** core routes. The
[live Sibley profile](https://therealjameswilson.github.io/before-oss/people/442c3d73-8804-5796-a788-91adb4fc15bf/)
shows the corrected category. Follow the separate [correction Test
workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47651191240)
for the GitHub test result.
