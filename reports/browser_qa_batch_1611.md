# Batch 1611: Oil Companies and profile checks

December 13, 2026. The live site was not changed. Built public data from the audited SQLite checkpoint and staged it with the last verified site source at `/before-oss/`. No runtime site code was changed in this batch.

| Check | Result |
| --- | --- |
| Python and structural checks | 108 tests passed; seven checks passed in the 200-profile audit |
| Astro and TypeScript | Build and type checks passed |
| Static build | 26,569 HTML pages; 69 public assets copied and size-verified (223,097,554 bytes) |
| Profile parity | 23,930 matching profiles, 26 public data shards, 11 former routes preserved |
| Internal links | All internal links resolve; 65,358 external URLs inventoried, not all rechecked live |
| Targeted browsers | Nine tests passed across phone, tablet, and desktop |
| Selected desktop accessibility | Five axe checks passed: home, directory, Oil Companies, a profile, and methodology |
| Protected identifiers | No unexpected full identifiers in 69 source assets or 26,640 built artifacts |

The staged Oil Companies category contains 21 people. It includes Henry E. Bourgoin's cited Socony-Vacuum employment and excludes the separately indexed Lucien J. Bourgein. Browser tests also check that the ONI and Justice affiliations are distinct, Trinity College is student status, and National Youth Administration work is not asserted to be payroll employment.

Stagechecksum omitted. The temporary preview ran for automated checks only. The [research report and checkpoint](research_batch_1611_documentary_service.md) provide the rebuild instructions. Previously verified temporary public build outputs were reclaimed to make room; no private checkpoint or archival evidence was removed.
