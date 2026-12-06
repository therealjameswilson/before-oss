# Batch 1403 public snapshot

This snapshot includes documentary reviews **1397–1403**, through
Box 667. It adds new evidence for Theodore Rousseau, Alvin Thomson Rowe
Jr., Eryl Rudlin, Stefan Rundt and Louis Ruppel, among others. The
[Box 667 audit](research_batch_1403_box667_closeout.md) explains why
Rushin’s earlier insurance employment is now qualified and no immediate
or last civilian employer is stated.

| Measure | Batch 1396 | Batch 1403 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,931 | 23,931 |
| Profiles with a documented attempt and source inspection | 23,931 | 23,931 |
| Profiles with a verified named employer | 813 | 814 |
| Profiles with a verified affiliation | 2,161 | 2,175 |
| Profiles with archival-review status | 11,778 | 11,699 |
| Public claims, including qualified and conflicting evidence | 16,457 | 16,605 |

Index, attempt, and archival-assessment coverage are **100%**.
Verified named-employer coverage is **3.4014%** and verified
affiliation coverage is **9.0886%**. An initial research attempt
does not mean a prehistory is complete.

## Local release checks

The `/before-oss` production build renders **26,213** routes,
including **23,931** direct profiles matching **26** public-data shards,
and **10** former profile routes. All internal links resolved.
The audit inventoried **55,623** distinct external destinations;
it did not request all of them.

The manifest verifies **67** assets totaling **199,613,136** bytes.
Manifest SHA-256:
`ccae98bf8c6e58abc1f909517532ca2692a3e9bddd00ca8dd578dbe044fc3bb1`.

Two production builds matched all **26,285** files. The sorted
path-and-content tree SHA-256 is
`67d0f8e624acf5813c8fac94e4129022a3696ae42f64e0327f78d51c425572d3`.
The production scan found **0** unexpected service-number matches.
All **20** Box 667 public profiles matched SQLite; the original
printed fields, row links, duplicate groups and supersessions were
unchanged.

The Python suite ran **1,449** tests; the one
ingestion-dependent skip passed separately. All **78** bounded
browser checks passed across desktop, phone and tablet: **9** for this
batch, **33** core interactions, **6** analysis, and **30** axe checks.

## Deployment

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47600102319)
successfully deployed [commit `dead602`](https://github.com/therealjameswilson/before-oss/commit/dead602925d3a86af29207b6fd4ebb98f629223c).
Independent HTTPS verification matched all **67** assets and found
**8** core routes, **82** source register pages, **213** direct
profile pages and **10** former-profile redirects. The direct check
covered all **184** indexed rows on pp. **401–404**, plus additional
bundle or legacy targets. The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
returned HTTP **200**.

The [companion hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/47600102199)
is separate from the deployment; the local release checks above
passed in full.
