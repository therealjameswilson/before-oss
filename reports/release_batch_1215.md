# Batch 1215 public snapshot

The release candidate adds **95** recorded source inspections and **30**
cited findings after the [Batch 1209 public release](release_batch_1209.md).
It includes [James B. Donovan's transition from civilian
work to OSS](research_batch_1211_page122_army_and_donovan.md),
[Edward O. Downes's newspaper and radio work](research_batch_1213_page123_army_and_downes.md),
[the page 123 closeout](research_batch_1214_page123_closeout.md), and
[Kenneth T. Downs's wire-service career](research_batch_1215_page124_army_and_downs.md).
There is no new verified oil-company employment.

The snapshot links **23,978** printed rows to **23,933** active profiles.
All have a recorded attempt; **22,894** have a documented source
inspection, **756** have a verified named employer, **1,850** have a
verified affiliation or status, and **22,954** were assessed for archival
follow-up. **1,039** lack a recorded source inspection. An attempt, a
source inspection, and a completed prehistory are different measures.

Local audit: **854** Python tests, the **200-profile** audit, and the
full static-profile and internal-link checks passed. The identifier
audit found no exposed full service number in **26,004** built files.
The first browser run exposed a missing explicit named-employer status
on Downs's record. It was corrected in the evidence, replayed and
regenerated; the corrected page-specific tests passed. A subsequent
run hit the machine's free-space limit. One earlier regenerable local
preview was removed, without removing a research file or public page.
The subsequent full run passed **78** browser checks, including **30**
accessibility checks, across desktop, phone and tablet.
Two independent local builds matched across **26,004** paths and
**491,660,665** bytes. Tree SHA-256:
`c827439ba6c2f9ec25b2052bdc592c2ae79ec86c64ea66868e2c89d30865d52c`.

The manifest matches **67** assets and **175,657,870** bytes,
SHA-256 `0dee3cecdcac6968fab67267eaa6a38766950cd76770d7d19d2a91bb3f3a7ecc`.
This report does not yet independently verify a GitHub Pages deployment.
