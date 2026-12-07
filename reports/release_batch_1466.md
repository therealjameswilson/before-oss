# Batch 1466 public snapshot

This cumulative release covers **227** filings in Boxes 724–730.
See the [Box 724](research_batch_1460_box724_closeout.md),
[725](research_batch_1461_box725_closeout.md),
[726](research_batch_1462_box726_closeout.md),
[727](research_batch_1463_box727_closeout.md),
[728](research_batch_1464_box728_closeout.md),
[729](research_batch_1465_box729_closeout.md), and
[730](research_batch_1466_box730_closeout.md) audits for the changes.

| Measure | Batch 1459 | Batch 1466 |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 | 23,978 |
| Active profiles | 23,930 | 23,930 |
| Profiles with a logged source inspection | 23,930 | 23,930 |
| Verified employment or self-employment profiles | 827 | 827 |
| Verified affiliation profiles | 2,263 | 2,278 |
| Primary archival-review profiles | 10,888 | 10,793 |

The source log covers all active profiles; it is not evidence
that every archival file was examined or that all research is
terminal. Verified employment coverage is **3.4559%** and verified
affiliation coverage is **9.5194%**. See [research coverage](research_coverage.md).

## Release checks

SQLite integrity, foreign keys, the 200-profile structural
audit, static type checking, and **1,695** Python tests passed.
**135** browser checks passed at desktop, tablet and phone
widths, including **30** accessibility checks and regressions
for all seven reviewed boxes. All **23,930** direct profiles
match **26** data shards and **11** stable former profile routes.
Internal links resolve in **26,333** HTML files, seven routes
added and none lost from Batch 1459. The independent redaction
audit found no unexpected identifier matches across **26,405**
artifacts. The link checker inventoried **56,054** external
URLs; this is not an exhaustive live-source access check.

The **67** manifest assets total **209,860,686** bytes. Manifest
SHA-256: `1f6412ea3898f750a534ae9081793688afac588f755325fa4e0a6bd35f79e43e`.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47720005375)
deployed [commit `f8e777f`](https://github.com/therealjameswilson/before-oss/commit/f8e777f61b8358f3c44d444ab4b1789d469e64c8).
Independent public HTTPS verification matched all **67** assets,
**289** direct profiles, **11** legacy redirects, **8** core routes,
and **88** source-register pages. The sample includes the seven
release bundles and all **92** index rows on printed pp. 439–440.

Direct checks confirmed the new text on the
[Soulier](https://therealjameswilson.github.io/before-oss/people/5e2ddd60-32e7-59d0-852e-e40a7417e178/),
[Soustelle](https://therealjameswilson.github.io/before-oss/people/827e491a-a547-522d-9b9a-51c3f6fe01db/),
and [Southworth](https://therealjameswilson.github.io/before-oss/people/58145339-5a55-546f-8488-e6e8d7e38a3b/)
profiles. The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
still shows the cited Humble Oil and Refining Company entry.
