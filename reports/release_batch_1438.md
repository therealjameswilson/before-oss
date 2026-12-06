# Batch 1438 public snapshot

This snapshot incorporates documentary reviews **1432–1438**,
covering **181** printed filings in Boxes 696–702 since the
[Batch 1431 release](release_batch_1431.md). It includes Lee Sharrar's
corrected [Humble Oil citations](research_batch_1436_box700_closeout.md),
Paul Sheeline's [schooling, student editing and distinct Army Air Forces service](research_batch_1437_box701_closeout.md)
and Gordon Shepard's [historically named St. Paul law firm](research_batch_1438_box702_closeout.md).

| Measure | Batch 1431 | Batch 1438 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with an attempt and source inspection | 23,930 | 23,930 |
| Confirmed/high named-employer profiles | 822 | 824 |
| Confirmed/high affiliation profiles | 2,230 | 2,244 |
| Primary archival-review profiles | 11,325 | 11,203 |

Current verified named-employer coverage is **3.4434%** and
verified-affiliation coverage is **9.3774%**. Index linkage,
documented attempts, first source inspection and archival assessment
are all **100%**; this does not establish a completed historical
research protocol for every person. The checkpoint contains
**45,147** attempts, **16,953** citations and **9,761** unique documents.
The [coverage report](research_coverage.md) lists status and confidence
counts separately.

## Pre-deployment verification

The staged build under `/before-oss` has **26,295** HTML files:
**26,294** directory-index routes plus 404, with no route lost from
Batch 1437. All **23,930** profiles match the **26** public shards,
and all **11** legacy redirects were checked. All internal links
resolve, and **55,883** external URLs were inventoried rather than
individually fetched. All **67** manifest assets (**205,712,924** bytes)
match. The independent identifier audit found **0** unexpected
matches in **26,367** artifacts.

The SQLite checks, 200-profile automated audit, all **1,568** Python
tests, static type checks and **141** browser checks passed,
including **30** axe checks across desktop, phone and tablet. An
initial browser run ended early with low disk space; the same
selection passed after retrying with the list reporter and traces off.

Public manifest SHA-256:
`ef293e69fe300ee4aa0fa3dcbfdccfc7ee17f221a99347928f996fb90ff68aba`.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47641588197)
deployed [commit `9181002`](https://github.com/therealjameswilson/before-oss/commit/91810026fc24f49ddb9cf8f7b52fe40fdd0b5dae).
Independent HTTPS verification matched all **67** assets and
verified **8** core routes, **85** source-register pages, **240**
direct profiles and **11** legacy redirects. The verification
included **230** printed rows on pp. 419–423 (46 per page) and the
reviewed evidence bundles for Boxes 696–702. The [Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
still shows Humble Oil, and the [live Gordon Shepard profile](https://therealjameswilson.github.io/before-oss/people/a61bdbcc-dc42-5d3e-b264-5b0e82c7f24c/)
shows the corrected period name of his law firm.

The separate [Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47641588235)
subsequently completed successfully for the same release commit.

## Resume

Use a private copy of the Batch 1437 checkpoint, then apply the reviewed
bundle and regenerate the coverage audit:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box702-closeout_batch-1438_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 703](../research/box703-opening_2026-12-06.md), **27** filings.
