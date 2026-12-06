# Batch 1417 public snapshot

This snapshot covers documentary reviews **1411–1417**, through
Box 681. It includes Anthony Scariano’s Capitol Police and student-era
employment, Joseph Savoldi Jr.’s dated Chicago Bears contract, Kurt
Schaffenberger’s work at Binder Studio, and narrower timing for Alan
Scaife’s Gulf Oil work. Gulf Oil remains on the Oil Companies page.
See the [Box 680](research_batch_1416_box680_closeout.md) and
[Box 681](research_batch_1417_box681_closeout.md) evidence audits.

| Measure | Batch 1410 | Batch 1417 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,931 | 23,931 |
| Profiles with a documented attempt and source inspection | 23,931 | 23,931 |
| Profiles with a verified named employer | 816 | 819 |
| Profiles with a verified affiliation | 2,187 | 2,199 |
| Profiles with primary archival-review status | 11,616 | 11,539 |
| Public claims, including qualified or conflicting evidence | 16,743 | 16,869 |

Index, research-attempt, source-inspection and archival-assessment
coverage are **100%**. Verified named-employer coverage is **3.4223%**
and verified affiliation coverage is **9.1889%**. These are coverage
measures, not a claim that each person's history has been resolved.

## Build checks

The `/before-oss` build has **26,257** HTML routes. **23,931** direct
profiles match **26** shards; **10** former profile routes and all
routes from the prior local build were preserved. All internal links
resolved. The audit inventoried **55,745** external URLs, not all
fetched. The public scan found no unexpected service-identifier
matches in **26,329** artifacts. All **67** manifest assets verified
(**202,048,804** bytes). Manifest SHA-256:
`c3cb8744dbafa7f6d326ac9c20cadcdc7265ce22056d641f6bcfea73053433ac`.

The first local static build hit a scratch-space limit while copying
assets. The generated HTML was intact; the local validation snapshot
materialized the same unmodified public assets as hard links to the
unchanged input tree, and the byte verifier confirmed the snapshot.
The hosted workflow uses the normal independent-copy build.
Two local builds produced the same **26,329** files and identical
path-and-content tree SHA-256:
`1f017afa63c9c3ee90875390bb8e8d563924f14c929e3bdff88765b2d02b2fae`.

The Python suite ran **1,486** tests with one checkpoint-dependent
skip; its affected test file passed against the populated database.
All **81** bounded release browser checks passed across desktop,
phone, and tablet: **12** Box 681 cases, **33** core interactions,
**6** analysis checks and **30** axe checks.

## Deployment

The [Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47615141183)
successfully deployed
[commit `b50d4b9`](https://github.com/therealjameswilson/before-oss/commit/b50d4b95421b5479886da687c3271249c111947f).
Independent HTTPS checks matched all **67** manifest assets and
verified **8** core routes, **83** source-register pages, **240**
direct profiles and **10** legacy redirects. The direct checks
cover all **230** printed rows on pp. **407–411** plus explicit
and legacy targets. The
[Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
is included among the verified core routes.

The separate [hosted Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47615141230)
passed, including the bounded site suite, source re-ingestion,
historical batch tests and public identifier scan. Both hosted
workflows reported an advisory about GitHub automatically running
older Action versions on Node.js 24; their jobs passed.
