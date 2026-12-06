# Batch 1410 public snapshot

This snapshot includes documentary reviews **1404–1410**, through
Box 674. It incorporates the earlier employers identified for
Chlorinda V. Russo and Joseph P. Russo, the earlier academic
appointments of Richard G. Salomon, and the roster evidence for
Anthony G. Sampatacacus. The [Box 674 audit](research_batch_1410_box674_closeout.md)
explains which roles remain temporally uncertain.

| Measure | Batch 1403 | Batch 1410 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,931 | 23,931 |
| Profiles with a documented attempt and source inspection | 23,931 | 23,931 |
| Profiles with a verified named employer | 814 | 816 |
| Profiles with a verified affiliation | 2,175 | 2,187 |
| Profiles with archival-review status | 11,699 | 11,616 |
| Public claims, including qualified or conflicting evidence | 16,605 | 16,743 |

Index, attempt and archival-assessment coverage are **100%**.
Verified named-employer coverage is **3.4098%** and verified
affiliation coverage is **9.1388%**. The public counts do not
imply that every historical question is answered.

## Local build and test evidence

The `/before-oss` build has **26,246** HTML routes. All **23,931**
direct profiles match **26** shards; **10** former profile routes
are preserved. The internal link audit found no unresolved links.
It inventoried **55,696** distinct external destinations, not all
of which were fetched.

The public manifest verifies **67** assets (**200,824,581** bytes).
Manifest SHA-256:
`115a0eb1387b82fc6666fbb421d63375b3f7be0e6f08ebf3250f7ae1cd02fdf5`.
Two builds produced the same **26,318** files, with path-and-content
tree SHA-256
`08b5e551539cc00f7bae3510a3c3032f2c9fb5582739c2aac87e7baab915f911`.
The full built-artifact scan found **0** unexpected service-identifier
matches. SQLite integrity, foreign keys and the **200**-profile audit
passed. The Python suite ran **1,459** tests; its one ingestion-dependent
skip passed separately against the private checkpoint.

The broad historical browser run was stopped after identifying
**14** failed legacy assertions. Two were confirmed to predate this
release from the published Batch 1403 snapshot: Batch 009 expects
Caltech in Kermit Roosevelt Jr.'s immediate section, where it had
already been moved to earlier roles; the alias test expects a
published wrestling heading for Joseph Savoldi Jr. that was already
absent. Other observed failures were in Batches 010–016 and 019–023.
The older tests remain available via `npm run test:e2e`. The
bounded release suite now explicitly selects eleven core interactions
by tag, plus the latest evidence batch, analysis and axe suites.
All **78** bounded browser checks passed: **9** Box 674, **33** core
interactions, **6** analysis and **30** axe checks across desktop,
phone and tablet.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47606960630)
deployed [commit `18b7923`](https://github.com/therealjameswilson/before-oss/commit/18b7923964446f21bc506cef76442f6aa7263da9).
Independent HTTPS checks verified all **67** public assets, **8** core
routes, **82** source-register pages, **240** direct profiles and
**10** legacy-profile redirects. The direct checks covered **230**
printed rows on pp. **404–408**, plus other explicit and legacy
targets. The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
returned HTTP **200**.

The separate [hosted test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47606960583)
was still running at the time of live verification.
