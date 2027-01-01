# Batch 1612 — civilian appointments and wartime transitions

Reviewed December 13, 2026. The checkpoint follows Batch 1611 and changes exactly 13 linked people. The project is not complete. A source inspection, a finding requiring review, and a verified employer are separate outcomes.

## Changes in the records

- **Ily Bratina:** A wartime OSS interview names the International Institute of Banking as his earlier workplace and identifies his intervening Army service. The existing banking claim and its citation links were revised in place; the vague bank-to-OSS chronology was not left in the dataset as a second job. The institute's legal identity and the last civilian employer remain open.
- **Daniel B. Desich:** The same board says he coached at the University of North Carolina. The university's 1938 football roster corroborates the institution, not his later coaching sport or appointment dates.
- **Harry T. Fultz:** The board documents earlier administrative work with the Federal Works Agency in Illinois, after Red Cross service in Albania. It does not establish a direct FWA-to-OSS transfer or an FWA subagency.
- **Anthony Stevens:** The State Department employment and the August 1943 loan from the department are separate relationships. The board records ongoing State Department pay after the detail and does not establish an end of employment.
- **John H. O'Keefe:** The uniquely agreeing protected comparison resolves the indexed lieutenant. His Signal Corps commission is documented; the last unit before OSS is not. **Clifford H. O'Rourke** was independently rechecked without duplicating the recorded Army and Cairo transfer entries.
- **James H. Oliver:** The wartime board and the Barnard academic record support the identity match. The report's Columbia wording does not create a second university employer. His existing Barnard entry remains qualified.
- **Larry Post:** State Department material supplies the Papapostoli alias. The review retains the Boston/New York discrepancy and does not treat a named newspaper, a precise title, or payroll as settled.
- **Charles N. Fisher and Charles O. Fisher** remain distinct. A matching name and rank do not override the protected-field discrepancy for the captain. American Tobacco remains a lead for the interview subject, not a published employer for the indexed person. **Frank G. Lazarus, Michael G. Mitchell, and Vangjel Prifti** also retain open identification questions. Mitchell's printed grade is not taken to establish an Army commission.

Main sources: [OSS board, PDF pp. 46–49](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=46), [UNC athletics roster](https://goheels.com/sports/football/roster/1938), [FWA archival guide](https://www.archives.gov/research/guide-fed-records/groups/162.html), [Foreign Service correspondence on Stevens](https://www.cia.gov/readingroom/docs/OBOPUS%20BGFIEND%20%20%20VOL.%2013%20%20%28BGFIEND%20OPERATIONS%29_0021.pdf#page=1), and [FRUS, Post alias in n. 4](https://history.state.gov/historicaldocuments/frus1946v06/d1). The board was inspected in the available searchable transcription. An OCR-disputed identifier is not treated as evidence of two distinct biographies without checking the original image or signed file.

## Coverage after the batch

| Measure | Result |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active person entities, all statuses | 23,930 |
| Confirmed or high-confidence identities | 7,897 |
| Active people with a logged attempt and source inspection | 23,930 / 23,930 |
| Logged attempts, all runs | 49,777 (+13) |
| People with verified named employment or self-employment | 889 / 23,930 (3.7150%, +3) |
| People with confirmed/high published affiliations | 2,490 / 23,930 (10.4053%, +4) |
| People primarily needing archival review | 9,472 (-3) |
| Personnel files marked digitized / examined | 11 / 8 |
| Possible duplicate groups | 720 |
| Conflicts in the coverage report | 849 |
| Citation records / distinct source documents | 20,722 / 11,625 |
| Commissioned / explicitly noncommissioned / indeterminate flags | 2,562 / 7,792 / 13,576 |

Claim confidence across the stored claims: **2,247 confirmed**, **8,908 high**, **7,006 medium**, **661 low**, **631 conflicting**, **14 unresolved**. Restricting to affiliation records with a named employer and an employment relationship (all publication statuses): **101 confirmed**, **1,105 high**, **367 medium**, **5 low**, **4 conflicting**, **1 unresolved**. The per-person verified-employer count is not the number of employer affiliations or citations.

Batch outcomes: 4 documented earlier employer, 1 verified employer, 4 needing identity review, 1 needing temporal review, 1 needing archival review, and 2 with conflicts. The [exact coverage JSON](research_coverage_batch_1612.json) reports the overall status and personnel-category distributions; 0 active people are `not_started`. That does not mean the entire name list has a verified pre-OSS history.

## Reproducibility and QA

- The bundle generator pins each source position, prior person state, and documentary decision. The original Batch 269 affiliation and claim keys identify the in-place chronology correction.
- All 13 target index rows were visually checked with name/rank crops excluding protected fields. Two independent SQLite applications agreed, replay was idempotent, immutable index fields and all 8 scoped tables outside the cohort were unchanged, and integrity and foreign-key checks passed. See the [scoped replay audit](audit_batch_1612_documentary_civilian_roles.json).
- 112 Python tests and the [200-profile audit](profile_audit_batch_1612.md) passed. The index has no sex/gender field; the data audit does not infer this stratum from names.
- The segregated static data snapshot includes 23,930 public profiles in 26 shards and 2,521 organizations. The public identifier scan found zero unexpected boundary matches. Private export copies (including the grouped NARA pull list and research attempts) live under ignored the local archive.
- The first static build ran out of disk space. After discarding temporary, reproducible output (the older Box 855/856 `dist` directories and Batch 1611 public-data staging copy), the `/before-oss` production build succeeded: 26,571 HTML pages, 23,930 matching profile pages, 11 stable former profile routes, and no broken internal links. The link checker inventoried 65,367 external URLs; that is not a live check of every citation. No research database or permanent exports were deleted. This local batch has not been pushed or deployed.
- The built-site identifier audit scanned 26,642 artifacts with zero unexpected protected matches. All 9 [batch browser checks](../site/tests/batch1612.spec.ts) passed on desktop, phone and tablet after narrowing two ambiguous test locators to the named sections. The desktop accessibility suite passed all 10 routes with no serious or critical axe findings.

## Resume

To recreate the batch, use the Batch 1611 checkpoint and run `python3 -m scripts.generate_batch1612_documentary_civilian_roles --help` and `python3 -m scripts.replay_scoped_evidence --help`. The [immutable snapshot command](../scripts/stage_public_snapshot.py) accepts `--database <checkpoint> --directory <empty-directory>`. Build the site from that projection with the `/before-oss` base path. Do not deploy private tables or the evidence staging directory.

The highest-value follow-ups are the Fisher and Mitchell personnel jackets and original board image, Liria mastheads (Library of Congress microfilm 3450), UNC staff records, and the Illinois FWA staffing register. Compare fresh leads against existing claims before importing them: [board pp. 50–51](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=50) already names people with documented employer findings, including Blythin, Stavanja and Whittinghill. Also review Doris Sharrai and Doris A. Sharrar (421:44–45) as separate printed rows; [the CIA biography](https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/) is evidence about Doris Sharrar's education and entry, not an authority to merge the two files or name her father's employer as hers.

The [existing public site](https://therealjameswilson.github.io/before-oss/) and [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/) both returned HTTP 200 during this session. The latter listed 19 people. Neither is this Batch 1612 snapshot.
