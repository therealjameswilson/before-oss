# Browser and export QA: Box 845

The release candidate was exported twice from audited SQLite copies. All **67** manifest
assets (**220,237,271** bytes) and the separate generated site data were byte-identical.
The Pages-base build generated **26,510** pages. All internal links resolved and all
**23,930** direct person profiles and **11** former-profile routes matched the exported data.
A full-service-number scan of the static build and all six reviewed evidence bundles since
the Box 840 release found no unexpected matches.

The current historical batch has nine browser checks: Windh's military company and separately
sourced civilian histories, Winkelhorn's employer and dated government assignment, and the
separation of the Wines filings and unpublished namesake leads. All nine passed across desktop,
phone, and tablet. The release suite passed **78** checks in total: those nine, **33** core
checks, **6** analysis checks, and **30** axe checks across the three device classes. Axe found
no serious or critical violations on the tested routes. The exhaustive external-link scan was
not rerun for this candidate; the closeout records rechecks of the key historical sources.

## Historical suite diagnostic

An unfiltered test invocation expanded to **1,632** tests. It was stopped after **18**
older test failures in `site/tests/site.spec.ts`: the historical official-pathways
scenario and Batches 009–025. The specific failed assertions involve older profile
expectations, for example a date-sensitive Caltech role expected in the immediate section
and an AMNH assertion that assumed only one expedition card. All **18** profile routes
involved in these failures were byte-for-byte identical in the Box 844 and 845 builds.
The official-pathways and Batches 009–012 failures were individually reproduced against
Box 844. This does not establish a result for the rest of the unfiltered suite.

The release gate runs the latest reviewed research batch, tagged core checks, analysis,
and accessibility. The unfiltered historical assertions still need a review against the
appropriate historical snapshot or an updated, evidence-based expectation; their failures
were not “fixed” by restoring superseded historical claims.
