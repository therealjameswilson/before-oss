# Batch 1609: Three earlier workplaces documented

December 13, 2026. Reviewed 13 separate profiles and visually verified the original name/rank fields in 13 index crops, excluding the serial column. The 1944 board interviews were inspected in public searchable text. Checked protected fields locally without reproducing them in the evidence bundle, notes, or public assets. No individual personnel jacket was opened.

## Findings

- **Timothy A. Pfeiffer — American University of Beirut.** The [wartime board entry LXXII, PDF pp. 18–19](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=18) uniquely agrees with the indexed protected field and reports earlier English teaching in Beirut. The printed lieutenant rank remains unchanged; the person classification reflects the interview's Navy Reserve commission. The interview dates an early intelligence appointment to October 1941 but calls it OSS retrospectively. The [NARA agency chronology](https://www.archives.gov/research/guide-fed-records/groups/226.html) places formal OSS establishment in June 1942. Neither a specific COI appointment nor Pfeiffer's exact teaching dates are asserted. The [university archive](https://www.aub.edu.lb/Libraries/asc/Collections/Pages/Directories.aspx) warns of gaps in wartime catalogs.
- **Alfred Magone — Federal Power Commission.** [Board entry XCII, PDF p. 23](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=23) gives the same name, rank and protected field and identifies earlier analyst work. The [RG 138 guide](https://www.archives.gov/research/guide-fed-records/groups/138.html) distinguishes the historical commission from the later Federal Energy Regulatory Commission. The earlier coarse Army occupation code is preserved and does not establish a separate publishing employer.
- **Geno L. Bertini — Great Atlantic & Pacific Tea Company.** [Board entry CXX, PDF p. 27](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=27) calls him Gino and reports work for A. & P. before Navy service. The protected field uniquely agrees after normalization of punctuation. The [period advertisement](https://tile.loc.gov/storage-services/service/ndnp/vi/batch_vi_hilfiger_ver01/data/sn85025007/00415663973/1910101101/0332.pdf#page=1) supports the historical employer name. Neither the worksite, job title, nor last workday is named.
- **Earlier service and unnamed occupations.** The [board's PDF p. 20](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=20) places Louis F. Arbucci in the Army before his 1944 OSS assignment. The civilian truck-driving sentence belongs to the next entry, Edwin L. Beane, not Arbucci. Beane's interview says April 1942 Army entry; the already linked Army record says May. Oliver Tassotti's [PDF p. 22 interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=22) specifically reports assisting in family stonecutting. No employer or pay was inferred for either occupation.
- **Filings and unresolved alternatives.** The [wartime Treasury record](https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-684-635267/content/fulltext/morgenthau-diaries-0966) corroborates Paul J. Paterni's existing Secret Service history, but the board's commission reference agrees only with the lieutenant filing. The corporal remains separate with no inherited employment. Two George variant filings share a protected field and remain conflicting; the Missoula hotel account was attached to neither. The Thomas G. Presutti, Mario J. Silvestri and Domenic J. Morabito interview leads did not establish secure linkage. Charles E. Hammond's reported State Department work remains unlinked to the index.

## Counts and QA

| Measure | Count |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with an initial source inspection | 23,930 / 23,930 |
| Recorded research attempts | 49,737 |
| Verified employer or self-employment | 883 / 23,930 (3.6899%) |
| Verified affiliation | 2,468 / 23,930 (10.3134%) |
| Primarily requiring archival review | 9,484 |
| Personnel files marked digitized / actually examined | 11 / 8 |
| Unresolved identities | 9,994 |
| Possible duplicate groups / conflict-flagged profiles | 720 / 845 |
| Commissioned categories / all other categories | 2,411 / 21,519 |
| Positive commissioned flag / all others (including unknown) | 2,559 / 21,371 |
| Citation records / unique documents | 20,628 / 11,548 |
| Claim-source links | 50,658 |

Six affiliations and claims, 13 review attempts, 30 citation records, and 19 claim-source links were imported. Three people gained verified earlier employers. No new last-civilian or immediate-predecessor assertion was made. The cohort dispositions were three earlier employer, one previously verified employer, two occupation only, three identity review, one temporal review, and three conflict. Employment/self-employment claims including unnamed work: 136 confirmed, 1,350 high, 580 medium, 22 low, three unresolved, and 11 conflicting. See the [coverage report](research_coverage.md) for overall dispositions and confidence totals. An initial inspection is not a completed prehistory.

The [independent replay](audit_batch_1609_documentary_workplaces.json) verifies stable results, immutable index data, intact linkage keys, and no changes outside the selected rows in eight tables. One hundred Python tests passed, along with all seven checks in the 200-profile audit. The public snapshot check verified 23,930 unique profiles, 23,978 source-row links, 26 gzip round trips, and the new evidence boundaries. The 69-asset protected-identifier scan found zero unexpected matches. The data was not deployed; no full HTML build was run for this batch. Disk space was reclaimed only from previously generated temporary snapshots, not from research checkpoints or source material.

## Resume

Regenerate the public data with `python3 -m scripts.stage_public_snapshot --database "$CHECKPOINT" --directory "$EMPTY_STAGE"`. The next cohort prioritizes a Detroit court job and the unresolved Bank of Italy lead.
