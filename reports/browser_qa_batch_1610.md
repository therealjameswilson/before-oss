# Batch 1610: Rendered-site checks

December 13, 2026. Staged the public data regenerated from the audited checkpoint with the last verified site source and dependency environment at the GitHub Pages project base path `/before-oss/`. No runtime site code was changed in this batch. The release was not deployed.

| Check | Result |
| --- | --- |
| Python and stratified data checks | 104 tests passed; all seven checks in the 200-profile audit passed |
| Astro and TypeScript | Zero errors or warnings; test TypeScript also passed after adding the new browser specification |
| Production build | 26,566 static HTML pages; 69 copied public assets, 222,930,594 bytes |
| Profile parity | 23,930 matching static profiles across 26 data shards; 11 former profile routes preserved |
| Internal links | All links resolve across 26,566 static HTML files |
| Targeted Playwright checks | Nine passed across desktop, phone and tablet |
| Selected desktop axe checks | Five passed: home, personnel directory, Oil Companies, one profile, and methodology |
| Protected-identifier audit | No unexpected matches across 69 source assets or 26,637 built artifacts |

The targeted profile checks distinguish earlier court employment from an immediate Army assignment, verified federal employment from the unresolved bank lead, and student or unnamed editing work from named civilian employment. The external-link check inventoried 65,349 distinct URLs but did not re-verify every one live.

checksum omitted. The build can be reproduced from the checkpoint in the [batch research report](research_batch_1610_documentary_assignments.md); the staged preview was served only while the automated checks ran. Temporary public exports from prior batches were reclaimed to make room. No private checkpoint or archival evidence was removed.
