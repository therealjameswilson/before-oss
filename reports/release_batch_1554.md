# Batch 1554 public snapshot

This update revisits **174** printed filings and **174**
distinct profiles in Boxes **812–817**. It verifies
new historical employer evidence without treating
earlier schooling, occupation categories or later
appointments as pre-OSS employment.

The [final box audit](research_batch_1554_box817_closeout.md)
distinguishes Eugene P. Warner's COI appointment
from later OSS duties, dates John S. Warner's earlier
bank work without inventing an exact transfer from
his bombardment group, and separates Sam Bass Warner's
and W. Lloyd Warner's faculty appointments. Northam
Warren Jr.'s company role remains a qualified claim.

All **23,978** printed rows are linked to **23,930**
active profiles. All active profiles have at least
one documented source inspection. The database records
**48,279** attempts, **847** verified-employer profiles
(**3.5395%**), **2,380** verified-affiliation profiles
(**9.9457%**), and **10,031** profiles chiefly needing
archival review. These are not counts of physical
files opened. **19,403** citations lead to **10,783**
distinct source documents. The [coverage report](research_coverage.md)
distinguishes source inspections, status and confidence.

## Release checks

- Independent replay matched the checkpoint across
  **10** tables. **1,820** Python tests and a
  **200-profile** structural audit passed.
- The Pages-base build verified **23,930** direct
  profiles in **26** shards and **11** former routes.
  Internal links resolved across **26,470** HTML
  files. **56,662** distinct external links were
  inventoried, not individually fetched.
- The **80** generated source and public artifacts
  matched the isolated SQLite export. All **67**
  built manifest assets matched (**218,788,009**
  bytes). Across **26,542** built artifacts, the
  identifier audit found no unexpected matches.
- All **90** targeted browser checks passed across
  desktop, phone and tablet: **21** research regression
  checks, **33** core interaction checks, **6** analysis
  checks and **30** accessibility checks.
- The [Oil Companies route](https://therealjameswilson.github.io/before-oss/oil-companies/)
  retains **19** documented profiles.

Manifest SHA-256:
`96f87c44fcc98f5b3b61cc612f26b0d437877a88825bef6bbc91a654cd74787f`.

Release commit `710fa8a3f7181514b0bcdf951bfdd26dcdb1fc51`
passed the [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/47900989031).
The independent live check matched all **67**
assets, **230** printed rows on pages 487–491,
**241** direct profiles, **11** former routes,
**8** core routes and **95** source-register pages.
The hosted Oil Companies page linked to **19**
distinct profiles. The push did not start hosted
tests; the Pages workflow ran by manual dispatch.
