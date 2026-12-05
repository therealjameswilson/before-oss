# Batch 1360 public snapshot

This release was generated from the closed private checkpoint following the
[Box 624 documentary review](research_batch_1360_box624_closeout.md).
It includes all reviewed changes since the
[Batch 1341 release](release_batch_1341.md), not just the Box 624 findings.
The static build uses neither the private SQLite database nor an API key.

| Measure | Batch 1341 | Batch 1360 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active profiles | 23,932 | 23,932 |
| Profiles with documented source inspections | 23,932 | 23,932 |
| Profiles with verified employers or self-employment | 800 | 805 |
| Profiles with verified affiliations | 2,055 | 2,095 |
| Profiles in archival-review status | 12,266 | 12,082 |
| Public claims, including qualified or conflicting evidence | 15,498 | 15,879 |

Index linkage is **23,978 / 23,978**. Research-attempt, source-inspection,
and archival-assessment coverage are each **23,932 / 23,932**. Verified-employer
coverage is **805 / 23,932 (3.3637%)** and verified-affiliation coverage is
**2,095 / 23,932 (8.7540%)**. An attempt or inspection does not mean the
person's pre-OSS history is complete. See [research coverage](research_coverage.md)
for the disposition and confidence breakdown.

The published data contain **2,106** organizations and **11,457** public
source entries. The oil-company category contains **20** people at **20**
historically named oil companies, including explicitly labeled qualified
work claims; it excludes bare professional affiliations.

The artifact verifier matched **67 assets** and **192,777,122 bytes** against
the manifest at both the export and build stages. Manifest SHA-256:
`8cd9941d9e7d7bad8d4fb9b5232ea053d9c41bc506512b99981b2d3635057c2b`.
The build rendered **26,132 pages**. The route check matched all
**23,932** profiles in **26** shards and **9** former profile routes.
The built output contained **zero** unexpected full service identifiers
across **26,204** scanned artifacts. All internal links resolved; the
internal check inventoried but did not request the external URLs.
The bounded release suite passed **84** browser checks on desktop, phone,
and tablet, including **30** axe accessibility checks. The historical
batch-pinned specifications were not rerun against this snapshot.

The release checks distinguish the two Peppino Puleo filings; separate the
matched filing's civilian police job from his immediate Army affiliation;
and preserve the different evidentiary limits on Alexander Puccinelli's
county office, Alice Provensen's animation work, and Henry Prunier's Army
assignment and studies.

The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/47550466056)
succeeded on December 5, 2026. Independent HTTPS checks against the
[release commit](https://github.com/therealjameswilson/before-oss/commit/a229029e6d317e796487944550470a5e97611454)
matched the manifest and all **67** assets on the live site. All **8**
core routes, **77** source-register pages and **138** direct profile
routes from printed pages 378–380 returned the expected content.

To reproduce the export from an approved closed checkpoint, run
`scripts/stage_public_snapshot.py` into an empty directory. Check the
export and build with `scripts/verify_deployed_release.py` and
`scripts/audit_public_identifiers.py` before publishing.
