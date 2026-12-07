# Batch 1517 public snapshot

The release collects **173** printed filings and **172** linked
profiles reviewed in Boxes **776–781**. Both Philip D Tierney rows
remain recoverable under one supported identity; an out-of-sequence
Tordter filing remains Box 780. The [Box 781 audit](research_batch_1517_box781_closeout.md)
documents the latest source and chronology corrections.

The database has **23,978** linked rows, **23,930** active profiles,
and **47,327** documented attempts. **838** profiles (**3.5019%**)
have verified employers; **2,341** (**9.7827%**) have verified
affiliations. **10,357** mainly require archival review. These
numbers describe the documents reviewed, not a census of confirmed
employers. See [coverage](research_coverage.md).

## Release checks

The independent checkpoint replay and 200-profile structural
audit passed. All **1,813** Python tests passed. The GitHub Pages
base-path build verified **23,930** direct profiles in **26** shards
and **11** former URLs. All internal links resolved across
**26,413** HTML pages; **56,377** external URLs were inventoried,
not exhaustively fetched. The protected-identifier audit found
zero unexpected values in **26,485** artifacts.
The isolated and publish-worktree builds matched byte for byte
across all **26,485** files. All **81** browser checks passed:
**12** Box 781 checks, **33** core checks, **6** analysis checks,
and **30** accessibility checks at desktop, phone, and tablet widths.

Release manifest SHA-256:
`c0cbd3ed698a6a799333c3348b26c3202cd06f92c0a7fce45f2f4f06e3d0d07e`.
All **67** manifest assets matched, totaling **215,863,147** bytes.

## Publication

The [successful GitHub Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/47815915061)
deployed [commit `4fa8426`](https://github.com/therealjameswilson/before-oss/commit/4fa8426044472610018b8ffe7e941f5cc6d679b0).
The [live site](https://therealjameswilson.github.io/before-oss/)
matched all **67** manifest assets. HTTPS checks verified **240**
direct profiles, covering all **230** printed rows on pp. **466–470**
plus other profiles referenced by the six reviewed evidence bundles,
as well as **11** former profile routes, **8** core routes and
**92** source-register pages. The [oil companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
remains available. GitHub reported a nonblocking Node.js 20
deprecation warning for actions in the workflow. The oil-company
page was separately verified live with **19** people.
The separate [hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/47815915188)
also passed, including the historical-batch tests and independent
identifier-redaction audit.

The snapshot date is correct, but the displayed update time
is 11:41:59 UTC instead of 11:57:15 UTC on December 7. SQLite
skipped a compact timezone offset. A tested follow-up fixes this
on the next public snapshot without changing the deployed evidence.
