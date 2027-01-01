# Batch 1614 — named employers, documented work, and separate identities

Reviewed December 13, 2026. This batch records 15 research follow-ups, adds 12 citation-backed affiliations, and corrects two older employment claims in place. The full historical list remains in scope.

## Findings

- **Lucien E. Conein:** The CIA Center for the Study of Intelligence article documents printing work beginning in 1936, including presswork and typesetting. It does not name the printing business or date the last shift. The old placeholder employer link and last-job flag are removed; the occupation and original citation remain visible.
- **Archibald B. Roosevelt:** The Library of Congress finding aid identifies 1940–1942 work for unnamed newspapers in Spokane and San Francisco. The source does not identify the individual companies or their order. The separate, named New York Herald Tribune appointment remains eligible. Neither correction equates an unnamed role with unemployment.
- **Rache S. Apostoi:** The protected comparison links the board's Apostol spelling to the printed filing, but both the interview and prior evidence establish military service, not a named civilian job. The old verified-employer status was changed to requires archival review.
- **Steven Javaras:** The exact name and matching protected fields connect the board and the Army enlistment card; the two records give Army entry dates two days apart. Greek Chicago sports history independently corroborates the athletic context, not a newspaper title. His earlier newspaper office and Camp Carson role are recorded separately.
- **Thomas B. Yale:** The board's Douglas Aircraft accounting lead was not published for the indexed person. The only exact-name Army card carries a compatible accounting occupation, but its protected field differs from the index field; the companion theater roster is not an independent bridge.
- **Nicholas G. d'Ecsery and Joseph J. Previte:** UCLA and Fordham respectively are documented study, not employment. Earlier military instruction or a military pathway is separately recorded. Earlier school attendance is not a claim of graduation.
- **Stanley Drozdrowsky, Joseph A. Korz, and Melvin L. McCrea:** Unique protected comparisons resolve the printed identities. The wartime interviews distinguish reported transfer origins, including the Signal Corps Enlisted Reserve Corps and the Signal Corps, from other earlier career details. The Chicago radio school and electric repair firm for Drozdrowsky remain unnamed. Earlier occupations are documented for Jack W. McConnell (forestry engineering) and Joseph Percic (coal mining), without inventing a company.

Main sources: [wartime OSS board, pp. 59–66](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=59), [Army enlistment series](https://catalog.archives.gov/id/1263923), [Library of Congress Roosevelt papers](https://findingaids.loc.gov/repositories/19/resources/2943), and [William J. Rust’s Conein article](https://www.cia.gov/resources/csi/static/Conein-Contrasts-and-Controversy.pdf#page=2).

## Audited coverage

| Measure | Batch 1614 |
| --- | ---: |
| Indexed rows retained and linked | 23,978 / 23,978 |
| Active person entities | 23,930 |
| Confirmed or high-confidence identities | 7,905 |
| People with a logged attempt and documented source inspection | 23,930 / 23,930 |
| Logged attempts | 49,809 (+15) |
| People with confirmed/high published affiliations | 2,504 / 23,930 (10.4639%, +8) |
| Verified named employer or self-employment | 887 / 23,930 (3.7066%, −1 corrected false positive) |
| Primarily requiring archival review | 9,467 |
| Personnel files digitized / examined | 11 / 8 |
| Commissioned / explicitly noncommissioned / unknown | 2,562 / 7,799 / 13,569 |
| Possible duplicate groups / conflict-flagged entities | 720 / 849 |
| Citation records / distinct source documents | 20,777 / 11,661 |

Overall claim confidence: **2,265 confirmed**, **8,912 high**, **7,006 medium**, **661 low**, **631 conflicting**, **14 unresolved**. Batch outcomes: 1 documented earlier employer, 2 identity review, 2 temporal review, 8 occupation only, 2 archival review. Per-status and category counts are in the [coverage JSON](research_coverage_batch_1614.json). A documented first source inspection is not a terminal historical finding.

The label review now has **55** cases: 42 with no named employer affiliation, 8 with named evidence below verification policy, and 5 with verified but unnamed employment. This is a review queue, not an automatic bulk reclassification. The two corrected legacy placeholders no longer count as named work; Roosevelt still counts for the earlier *Herald Tribune*. A literal follow-up check found zero high-confidence published employment links to canonical organizations beginning with “Unidentified” or “Unnamed”; that is not a check for all possible placeholder wording.

## QA and resume

- All 15 target index rows were visually checked using serial-free name/rank crops. The [replay audit](audit_batch_1614_dated_work_and_identities.json) records the two existing affiliation/claim IDs corrected without replacing their original citations. Independent copies agreed, replay is idempotent, no out-of-scope records changed, and the foreign-key and integrity checks passed.
- 120 Python tests and the [stratified audit of 200 people](profile_audit_batch_1614.md) passed. Private derived exports, research attempts, the NARA pull list, and the employer-label review CSV live in ignored the local archive.
- The `/before-oss` local build generated 26,571 HTML pages. All 23,930 direct profiles and 11 former profile routes matched the projection, and all internal links resolved. The checker inventoried 65,370 external URLs; it did not individually fetch them. The protected identifier audit scanned 26,642 artifacts with zero unexpected matches.
- All 12 targeted [browser checks](../site/tests/batch1614.spec.ts) passed on desktop, phone and tablet. Five selected desktop accessibility checks passed with no serious or critical axe findings. No push or deployment was made in this batch.
