# Batch 1529 public snapshot

This release covers **135** printed filings and **135** distinct
profiles revisited across Boxes **788–793**. The
[Box 793 audit](research_batch_1529_box793_closeout.md)
documents the final cohort. The six evidence bundles preserve
separate employer, volunteer, institutional and military
histories, and retain disagreements and qualified dates.

The release links **23,978 / 23,978** index rows to **23,930**
people. It captures **47,632** documented research attempts
and an attempt for every active profile, not complete
individual histories. **844** profiles have a verified
employer (**3.5270%**); **2,357** have a verified affiliation
(**9.8496%**). **10,258** chiefly require archival review,
distinct from the **23,930** assessed for archival review.
There are **18,909** claim-source links and **10,536** unique
source documents. Full counts: [research coverage](research_coverage.md).

## Release checks

- Independent checkpoint replay and byte-identical evidence bundle
  regeneration passed. All **1,814** Python tests and the
  **200-profile** structural audit passed.
- The project-path build verified **23,930** direct profiles across
  **26** shards and **11** former routes. All internal links
  resolved in **26,433** HTML files; **56,463** external URLs
  were inventoried, not fetched individually.
- There were zero unexpected protected identifiers across
  **26,505** built public artifacts. All **67** manifest assets
  matched (**216,836,205** bytes). All **80** tracked snapshot
  files were compared byte for byte with the isolated export.
- All **93** targeted browser checks passed: **24** cohort regression
  checks, **33** core, **6** analysis, and **30** accessibility
  checks across desktop, phone and tablet. The oil-company
  directory retained **19** distinct profiles.

Release manifest SHA-256:
`190af659bb80761a5792625dbff2f6007246fe4a7fe696de1e121fd2c7642dbf`.

## Publication

The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/47843458202)
succeeded for commit `4a935e10c815eebefe875faeaf5531d270f7d5c8`.
An independent HTTPS check matched the live manifest and all
**67** manifest assets (**216,836,205** bytes). It verified
all **184** printed rows on p. 474–477, **195** direct profiles,
**11** former profile routes, **8** core routes and **93** source
register pages. The live [oil-company directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
links to **19** distinct profiles. The separate
[hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/47843458204)
is tracked independently of deployment.
