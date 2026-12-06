# Batch 1396 public snapshot

This release includes documentary reviews **1390–1396**, through Box
660. It adds Franz Rosenthal’s earlier teaching and Army training,
preserves the conflicting reserve evidence for John Rosenfield, and
incorporates the earlier corrections and affiliations documented in
[the working audit](../RESEARCH_STATUS.md). The site remains a
research publication, not a completed history for every listed person.

| Measure | Batch 1389 | Batch 1396 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,932 | 23,931 |
| Profiles with an attempt and source inspection | 23,932 | 23,931 |
| Verified named-employer profiles | 810 | 813 |
| Verified-affiliation profiles | 2,150 | 2,161 |
| Profiles with archival-review status | 11,853 | 11,778 |
| Public claims, including qualified or conflicting evidence | 16,365 | 16,457 |

Index and documented-attempt coverage are **100%**. The working
checkpoint has verified named employers for **3.3973%** of profiles
and verified affiliations for **9.0301%**. The net loss of one active
profile reflects the [Rogne / Rockne reconciliation](research_batch_1392_box656_closeout.md),
not removal of an index row.

## Local release checks

The GitHub Pages base-path build rendered **26,197** HTML pages,
including **23,931** profiles matching **26** data shards and
**10** legacy redirects. All internal links resolved; **55,545**
distinct external URLs were inventoried, not all fetched. The
production identifier audit scanned **26,269** files and found no
unexpected full service identifiers. The Python suite ran **1,424**
cases with one ingestion-dependent skip, which passed separately.

Manifest verification covered **67** exact-sized and hashed
public assets (**198,211,174 bytes**). Manifest SHA-256:
`de5d70b028a068e1d36443ac6afd07bf3df93d1dd70d6017fc9be5dadffb8e40`.

Two clean production builds matched all **26,269** files. Sorted
path-and-content tree SHA-256:
`0335baa378c8a7b75b12da6684e26aa0ccd95873fc7be11b47d7cedd91b3c31b`.
All **78** bounded Playwright checks passed across desktop, phone
and tablet: **9** release-specific, **33** core interaction,
**6** analysis, and **30** axe accessibility checks.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47590600305)
deployed [commit `29fbe2d`](https://github.com/therealjameswilson/before-oss/commit/29fbe2d6e22f085ee81a1cdaff2c875e114166f2).
Independent HTTPS verification matched the **67** assets and
confirmed **8** core routes, **81** source register pages, **239**
direct profiles, and **10** legacy redirects. The five checked
printed pages (**388, 397–400**) contain **230** indexed rows;
additional direct targets come from the evidence bundles or legacy
redirects. The initial verifier treated a former Rockne ID as a
direct profile. The follow-up checks the static redirect against the
committed target map and individually checks the mapped destination.
Its **18** focused unit tests passed.

A separate live check confirmed [Rosenthal’s updated profile](https://therealjameswilson.github.io/before-oss/people/b1d00675-6fde-5c54-8235-a3e0fc9911c8/)
and the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).
The [companion test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47590600381)
has its own result, separate from Pages deployment.
