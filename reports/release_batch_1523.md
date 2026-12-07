# Batch 1523 public snapshot

This update brings together **170** printed filings and **170**
linked profiles reviewed in Boxes **782–787**. The [Box 787
audit](research_batch_1523_box787_closeout.md) documents the
last cohort and links the new employer, affiliation and
military-history findings.

The staged database links **23,978 / 23,978** source rows to
**23,930** people. There are **47,497** documented attempts;
attempt coverage is **23,930 / 23,930**, not a claim of
completed individual research. **844** profiles have a verified
employer (**3.5270%**) and **2,351** a verified affiliation
(**9.8245%**). **10,302** profiles primarily require archival
review, distinct from the **23,930** assessed for archival
review. There are **18,813** claim-source links and **10,492**
unique source documents. See the [coverage report](research_coverage.md)
for the recorded confidence breakdown and research statuses.

## Release checks

The 200-profile structural audit, independent checkpoint
replay, byte-identical bundle regeneration, and **1,814**
Python tests passed. Public assets were generated from an
isolated SQLite checkpoint without NARA API access. The
project-path build verified **23,930** direct profiles in **26**
shards and **11** former routes. All internal links resolved
across **26,427** HTML pages; **56,438** external URLs were
inventoried, not fetched individually. The identifier audit
found zero unexpected matches across **26,499** public artifacts.
All **67** manifest assets matched (**216,491,762** bytes).
The **80** tracked snapshot files were compared byte for byte
to the isolated export before commit.
All **138** local browser checks passed: **69** across the six
reviewed cohorts, **33** core, **6** analysis, and **30**
accessibility checks on desktop, phone and tablet.

Release manifest SHA-256:
`d044d100ac55861b41f4eb82b8982793d6f8a936ddf8e6f4eec93933c6992f1a`.

## Publication

[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/47828412477)
succeeded for commit `755c6a4fe89bd2ce098798767b76e4c49766b8ae`.
An independent HTTPS check matched the live manifest and all **67**
manifest assets (**216,491,762** bytes) to that commit. It checked
all **230** printed rows from PDF pages 470–474 against the public
profile lookup, **241** direct profiles, **11** former profile routes,
**8** core routes, and **93** source-register pages.
The [oil-company directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
loaded and linked to **19** distinct profiles.
The separate [hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/47828412072)
is tracked independently of the deployment.
