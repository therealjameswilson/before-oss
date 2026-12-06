# Batch 1431 public snapshot

This snapshot incorporates documentary reviews **1425–1431**, through Box 695. New evidence includes Peter H. Selz's work at Brooklyn's Rheingold Brewery before the Army, Alf Seierstad's dated merchant-vessel engagements, and Gerhart Seger's several distinct early newspaper and institutional roles. See the [Box 694 audit](research_batch_1430_box694_closeout.md) and [Box 695 audit](research_batch_1431_box695_closeout.md).

| Measure | Batch 1424 | Batch 1431 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with an attempt and a source inspection | 23,930 | 23,930 |
| Confirmed/high named-employer profiles | 821 | 822 |
| Confirmed/high affiliation profiles | 2,217 | 2,230 |
| Primary archival-review profiles | 11,436 | 11,325 |

Linkage, attempts, initially inspected sources, and archival assessment are at **100%**, but not every person has a completed research protocol. Verified named-employer coverage is **3.4350%** and verified-affiliation coverage is **9.3188%**. See the [coverage report](research_coverage.md) for status and confidence counts.

## Verification

The staged build under `/before-oss` contains **26,284** HTML files, including **26,283** directory-index routes plus 404. No directory route from Batch 1424 or Batch 1430 was lost. All **23,930** direct profiles match the **26** profile shards and the **11** stable legacy redirects were checked. All internal links resolve. The check inventoried **55,834** external URLs, not all fetched. All **67** manifest assets matched (**204,494,438** bytes). The identifier audit found no unexpected matches across **26,356** artifacts. Manifest SHA-256:

`779ce05d96a12c672c7ff189a75d2de0bf049f1b16df39b6f3e0f08fd7adc7c9`.

SQLite integrity and foreign-key checks, the **1,541** Python tests, the automated **200**-profile audit and static type checks passed. **84** browser checks passed on desktop, tablet and phone: **33** core, **6** analysis, **30** accessibility, **6** Box 694 regressions and **9** Box 695 checks. The Albert B Seitz row is now confidently linked with an explicit evidence note; neither raw fields nor membership changed. The source index has no gender field, so the automated audit does not infer that demographic stratum from names.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47631393948) successfully deployed [commit `5ef8f95`](https://github.com/therealjameswilson/before-oss/commit/5ef8f959eb16634e3d438e6756033543c735f371). Independent HTTPS verification matched all **67** manifest assets and checked **8** core routes (including Oil Companies), **85** source-register pages, **241** direct profiles and **11** legacy redirects. The scope covers all **230** printed rows across pp. **415–419**, plus the required legacy destinations and explicit evidence selections.

The [separate Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47631393943) also completed successfully for the same commit.
