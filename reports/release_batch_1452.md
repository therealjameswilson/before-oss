# Batch 1452 public snapshot

This release packages documentary reviews **1446–1452**:
**195** filings in Boxes 710–716 since the [Batch 1445
release](release_batch_1445.md). It adds documented earlier
employers for [Curt Siodmak](research_batch_1451_box715_closeout.md)
and [Selby Skinner](research_batch_1452_box716_closeout.md);
also see the [Simollari date conflict](research_batch_1448_box712_closeout.md),
the [Simon filing safeguards](research_batch_1449_box713_closeout.md),
and [Nathan Sinai's municipal and academic appointments](research_batch_1450_box714_closeout.md).

| Measure | Batch 1445 | Batch 1452 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged attempt and source inspection | 23,930 | 23,930 |
| Verified named-employer profiles | 824 | 826 |
| Verified affiliation profiles | 2,248 | 2,255 |
| Primary archival-review profiles | 11,115 | 10,984 |

Verified named-employer coverage is **3.4517%** and verified
affiliation coverage is **9.4233%**. A logged attempt and
archival assessment are not a completed research protocol.
See [coverage](research_coverage.md) for counts and definitions.

## Release checks

SQLite integrity, foreign keys, the 200-profile audit, static
type checking, and all **1,635** Python tests passed.
**144** selected browser checks passed on the verified build,
including **30** axe checks across phone, tablet and desktop.
An initially mismatched region selector was corrected and all
nine Batch 1452 browser checks were rerun successfully.

The Pages-base build has **26,322** HTML files: **26,321**
routes plus 404. Three organization routes were added relative to
Box 715 and no previous route was lost. All **23,930** profiles
match **26** public shards, **11** legacy redirects resolve and
all internal links pass. **56,004** external URLs were
inventoried, not all fetched.

The release manifest lists **67** public data assets
(**208,565,718** bytes). SHA-256:
`f6e938d96af35f366c893180e2fe32ba7323397750e49d7ecbe683f44f01eed9`.
No unexpected private identifiers were found in an independent
scan of **26,394** build artifacts.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47661497121)
successfully deployed [commit `507f98d`](https://github.com/therealjameswilson/before-oss/commit/507f98de559f71fb46b9f725ebc5d31e1ef57228).
Independent HTTPS verification matched all **67** committed assets,
**287** direct profiles, **11** legacy redirects, **8** core routes,
and **87** source-register pages. The sample includes **276**
printed rows from pp. 426–431 and all seven release bundles.

The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
still includes the cited Humble Oil entry. Direct checks confirm
the earlier Canton and Tempe appointments on [Skinner's profile](https://therealjameswilson.github.io/before-oss/people/e2091fc8-1b40-5fc6-80ba-f872a77d80c0/),
the separated dam and company chronology on [Skinnarland's profile](https://therealjameswilson.github.io/before-oss/people/17aaf245-c010-5293-9c13-d5d7521152ab/),
and the qualified French Army language on [Skarzynski's profile](https://therealjameswilson.github.io/before-oss/people/4b69316a-508c-5861-ba82-40c916108f83/).
The [separate CI Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47661496985)
tracks the independent test run.
