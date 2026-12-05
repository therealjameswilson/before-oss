# Batch 1389 public snapshot

This static snapshot contains reviewed Batches **1383–1389**. It
includes the [Box 653 correction](research_batch_1389_box653_closeout.md):
the verified Yale law professor attribution was removed from the
indexed Fred Rodell. His documented restaurant work has no named
employer. The public exports do not expose the private research
database or full service numbers.

| Measure | Batch 1382 | Batch 1389 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,932 | 23,932 |
| Profiles with a documented attempt and source inspection | 23,932 | 23,932 |
| Verified named-employer profiles | 811 | 810 |
| Verified-affiliation profiles | 2,137 | 2,150 |
| Profiles in archival-review status | 11,904 | 11,853 |
| Public claims, including qualified or conflicting evidence | 16,267 | 16,365 |

The complete index and documented inspections do not imply completed
historical prehistories. Batch 1389 has **3.3846%** verified-employer
coverage and **8.9838%** verified-affiliation coverage.

## Local release validation

The GitHub Pages base-path build rendered **26,185** HTML pages. The
profile validator verified all **23,932** static profiles against **26**
data shards plus **9** legacy profile redirects. All internal links
resolved; **55,503** distinct external URLs were inventoried, not all
requested. The public identifier audit found no unexpected full service
numbers across **26,257** files.

The staged and built manifests agreed on **67** public assets
(**197,319,441 bytes**). Manifest SHA-256:
`5c5ef2ea7cf738219851b9c5e5f22d352f6fa2697ebaf70edb7a2abd5d176eda`.
The release tests include direct profiles, Rodell's corrected occupation
and absence of the rejected employer from the download, Cornelia
Rockwell's qualified immediate affiliation, Sverre Rockne's voyage,
and the direct oil-company category.

All **81** bounded browser checks passed across desktop, phone and
tablet: **12** release-specific, **33** core interaction, **6** analysis,
and **30** axe accessibility checks.

Two clean production builds matched all **26,257** files. Sorted
path-and-content tree SHA-256:
`8cd1232318728060a02e5f6a348e77481cd204abe8c00684ea1d8a85a56170e9`.

## Deployment verification

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47582560472)
successfully deployed [commit `b66f171`](https://github.com/therealjameswilson/before-oss/commit/b66f17138063de29cfd2d04710b61decd5edf21f)
on December 5, 2026. Independent HTTPS verification matched the exact
manifest and all **67** listed assets, **8** core routes, **80** source
register pages, and **230** direct profiles for **230** index filings
on printed pp. **393–397**. A separate live check confirmed [Fred
Rodell's corrected record](https://therealjameswilson.github.io/before-oss/people/468321a5-f1c1-5a97-91e0-a34d4f9d169d/)
and the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).
The [companion test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47582560471)
was still running when live verification finished.
