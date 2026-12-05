# Batch 1382 public snapshot

This snapshot includes reviewed Batches **1372–1382** and is generated
from the closed private checkpoint for the [Box 646 review](research_batch_1382_box646_closeout.md).
No private database or credentials are needed to use the static site.

| Measure | Batch 1371 | Batch 1382 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,932 | 23,932 |
| Profiles with documented source inspection | 23,932 | 23,932 |
| Profiles with verified named employment or self-employment | 807 | 811 |
| Profiles with a verified affiliation | 2,108 | 2,137 |
| Profiles in archival-review status | 11,989 | 11,904 |
| Public claims, including qualified or conflicting evidence | 16,039 | 16,267 |

All rows are linked. All active profiles have an attempt, a source
inspection and an archival assessment, but inspection is not a
completed historical research protocol. Verified-employer and
verified-affiliation coverage are **3.3888%** and **8.9295%**.
The public projection contains **2,150** organizations and **11,836**
public source entries. See the [coverage report](research_coverage.md)
for database-level counts.

## Local release validation

The manifest verifier matched **67 assets** and **196,385,759 bytes**
at the export and production build stages. Manifest SHA-256:
`708af4d3d3f8f14e71ebf3c653ac82130735daa46057b4cae3db3b6dc23163cc`.
The base-path build rendered **26,178** HTML pages. All **23,932**
profiles in **26** shards and **9** former profile routes matched.
All internal links resolved; **55,461** external URLs were inventoried,
not all requested. The production scan found no unexpected full
service identifiers across **26,250** artifacts.

The bounded Playwright release suites passed **87** checks across
desktop, phone and tablet, including **30** axe checks. The release
tests cover Rioch’s earlier and immediate roles, Ripley’s nonemployment
affiliations, Riplow’s corrected timeline, Riess’s newspaper records,
and the direct oil-company route without the postwar Ripkowski lead.
The 812 historical batch suites are not part of the bounded release run.

Two clean production builds independently matched all **26,250**
files. Sorted path-and-content tree SHA-256:
`9131c7b44446cf762a3f40208a8a7512221afe085c58e011e44ae29ece89a639`.

## Live verification

The [GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47575164649)
deployed [release commit `5c81876`](https://github.com/therealjameswilson/before-oss/commit/5c81876d3dc985659223559e395712e456a4c41b)
on December 5, 2026. Independent HTTPS verification matched the exact
manifest and all **67** listed assets, **8** core routes and **79**
source-register pages. The **368** index filings on printed pp.
**386–393** resolved to **366** distinct, directly loaded profiles.
Separate live content checks confirmed the updated Rioch and Riplow
profiles and the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).
The separate [GitHub test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47575164631)
also completed successfully.
