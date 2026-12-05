# Batch 1371 public snapshot

This snapshot is generated from the closed private checkpoint following
the [Box 635 documentary review](research_batch_1371_box635_closeout.md).
It incorporates reviewed evidence from Batches 1361–1371 and the fix
that withholds sensitive record-type notes in public profiles. The
site needs neither a private database nor an API key at runtime.

| Measure | Batch 1360 | Batch 1371 |
| --- | ---: | ---: |
| Printed source rows | 23,978 | 23,978 |
| Active profiles | 23,932 | 23,932 |
| Profiles with documented source inspections | 23,932 | 23,932 |
| Profiles with verified employers or self-employment | 805 | 807 |
| Profiles with verified affiliations | 2,095 | 2,108 |
| Profiles in archival-review status | 12,082 | 11,989 |
| Public claims, including qualified or conflicting evidence | 15,879 | 16,039 |

The data link **23,978 / 23,978** printed rows. Research-attempt,
source-inspection and archival-assessment coverage each reach
**23,932 / 23,932** profiles. Verified employer and affiliation coverage
are **3.3721%** and **8.8083%**, respectively. An attempt is not completed
research. See the [coverage report](research_coverage.md) for the status
and confidence distributions. The public data contain **2,121**
organizations and **11,630** source entries.

## Local release validation

The manifest verifier matched **67 assets** and **194,285,783 bytes**
at the export and production build stages. Manifest SHA-256:
`fa01ffd1be09150524c76237639827f1d0698b841fc89452dc46d946e7071211`.
The base-path build rendered **26,148** pages. All **23,932** profiles
in **26** shards and **9** former profile routes matched. All internal
links resolved; the check inventoried external URLs without requesting
all of them. The production scan found no unexpected full service
identifiers in **26,220** artifacts.

Release tests cover the frozen production counters, the standalone
oil-company route, the separate internment and merchant work evidence for
Constantino Reboa, Olive Reddick's faculty appointment, Conyers Read's
concurrent civilian roles, and withholding sensitive index notes.
All **84** bounded browser checks passed across desktop, phone and
tablet, including **30** axe checks. Historical batch-pinned specs
were not rerun against this snapshot.

GitHub Pages deployment and independent live manifest verification are
tracked separately from these local checks.
