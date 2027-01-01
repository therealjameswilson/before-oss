# Batch 1613 — civilian work, military transfers, and separate filings

Reviewed December 13, 2026. Seventeen people received documented follow-up. The batch adds ten affiliation claims and revises one existing affiliation and claim in place. It does not close the full research queue.

## Findings

- **Robert Blythin:** The board documents work assisting the general counsel in General Electric's Lamp Department. The 1937 Western Reserve commencement program corroborates his law studies, not a university job. His previously documented law firm is a separate employer; their order and dates remain open.
- **Scott R. Dickinson:** A unique protected comparison resolves the major. The board distinguishes his civilian mechanical engineering from direct recruitment out of the Army's Middle East ordnance section. No civilian engineering firm is named.
- **Francis E. Eastwood, Francis J. McDonough, Gabriel Odalovich and Perry G. Dodd:** Earlier military work or training is documented. Odalovich's sheet-metal factory occupation is reported, but the firm and whether it was his last civilian job are unknown. None of these postings was made an immediate transfer solely from chronology.
- **Edward F. Scott:** A unique protected agreement supports one filing (417:28) for the board's sergeant and earlier infantry training. The two nearby same-name filings retain their separate identities; printed rank or shared box is not enough to transfer the claim.
- **Robert/Robin S. Nowell and Doris Sharrai/Sharrar:** The distinct rows and investigation notes remain visible. Shared protected evidence in the Nowell pair or spelling similarity in the Sharrar pair does not authorize a merge. Sharrar's school attendance and civil-service exam do not establish an intervening employer.
- **Donald C. Wilson:** His actual stenographic and clerical work in Salem, Ohio is still documented. The existing affiliation and claim keys now explicitly carry an unnamed employer, with the placeholder organization link removed. The Army entry date no longer supplies a final civilian employer or job-end date. The prior citation links are retained, and the scope replay confirms no out-of-cohort change. This removes one false positive from the named-employer metric.
- **Donovan E. James and Frank M. Hill:** Similar names or rank did not settle the protected linkage. An optical business and an Army finance officer remain leads, not facts about the indexed people.

Primary references: [wartime board, PDF p. 50](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=50), [wartime board, PDF p. 55](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=55), [Western Reserve commencement program](https://collections.americanjewisharchives.org/ms/ms4787/ms4787.178.065.0426.pdf#page=22), and [CIA historical account of Doris Sharrar](https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/). The accessible board transcription identifies these entries; no full board or index serial numbers are reproduced in the evidence bundle.

## Coverage

| Measure | Final audited snapshot |
| --- | ---: |
| Indexed rows retained and linked | 23,978 / 23,978 |
| Active person entities | 23,930 |
| Confirmed or high-confidence identities | 7,902 |
| People with a logged attempt and documented source inspection | 23,930 / 23,930 |
| Research attempts | 49,794 (+17) |
| People with a confirmed/high published affiliation | 2,496 / 23,930 (10.4304%, +6) |
| Verified named employer or self-employment under the current rule | 888 / 23,930 (3.7108%, -1 corrected false positive) |
| Primarily requiring archival review | 9,470 |
| Personnel files digitized / examined | 11 / 8 |
| Commissioned / explicitly noncommissioned / unknown | 2,562 / 7,796 / 13,572 |
| Possible duplicate groups / conflict-flagged entities | 720 / 849 |
| Citation records / distinct source documents | 20,752 / 11,646 |

Across all stored claims: **2,256 confirmed**, **8,909 high**, **7,006 medium**, **661 low**, **631 conflicting**, and **14 unresolved**. Batch outcomes: 1 documented earlier employer, 3 occupation only, 3 temporal review, 5 identity review, 3 archival review, and 2 conflicts. Overall status counts are in the [coverage export](research_coverage_batch_1613.json). Zero active `not_started` cases does not mean that every historical protocol is complete or every affiliation resolved.

## Employer status review

The new [read-only review command](../scripts/export_employer_status_review.py) uses the same eligibility predicates as the coverage report. There are **56** active profiles labeled `verified_employer_found` without qualifying evidence under that policy: 43 with no named employer affiliation, 8 whose named evidence falls below policy, and 5 with verified employment but no employer name. The private CSV is a review queue, not an automatic set of reversals.

A separate spot check found two legacy records that use employer placeholders despite passing the current aggregate rule. Review these before claiming a clean named-employer count: the Spokane/San Francisco newspapers on **Archibald B. Roosevelt** (the [Library of Congress papers](https://findingaids.loc.gov/repositories/19/resources/2943) name the earlier New York Herald Tribune separately), and the Kansas City printer on **Lucien E. Conein**, whose [scholarly biography](https://beforethequagmire.com/Before_the_Quagmire_by_William_J._Rust/About_the_Author_files/Conein-Contrasts-and-Controversy.pdf#page=2) supports the occupation without naming the shop.

## QA and resumption

- All 17 index rows were visually verified with name/rank crops that excluded the serial column. Two independent SQLite copies replayed identically; the import was idempotent, eight out-of-cohort tables were unchanged, and both integrity and foreign-key checks passed. See the [replay audit](audit_batch_1613_documentary_review.json).
- 117 Python tests and the [200-profile audit](profile_audit_batch_1613.md) passed. The generated public-data snapshot contains 23,930 people, 26 shards, and 2,523 organizations. Private exports under the local archive include the status-review CSV, NARA pull list, and attempts.
- The `/before-oss` production build passed with 26,572 pages, all 23,930 profile routes matching SQLite projections, and 11 stable former profile routes. All internal links resolve; 65,370 external URLs were inventoried but not individually fetched. The built export's identifier scan covered 26,643 artifacts with zero unexpected matches.
- All 12 [batch browser checks](../site/tests/batch1613.spec.ts) passed across desktop, phone, and tablet. Five selected desktop accessibility checks (home, directory, oil companies, a direct profile, analysis) passed without serious or critical axe violations. This batch has not been pushed or deployed.

Recreate using `python3 -m scripts.generate_batch1613_documentary_review --help` and `python3 -m scripts.replay_scoped_evidence --help` with the Batch 1612 baseline. To refresh the status queue, run `python3 -m scripts.export_employer_status_review --database <final-checkpoint> --output <new-private-csv>`; it will not replace prior files. Build with `python3 -m scripts.stage_public_snapshot --database <final-checkpoint> --directory <empty-directory>`.

Other follow-ups: the [NPS radio-school account](https://www.nps.gov/articles/instructing-for-dangerous-missions.htm) does not supply enough corroborating identifiers to attach the reported Balsamo and Barlow roles to their printed filings. Seek their signed jackets or instructional rosters rather than promoting those tentative matches. The Donovan James and Nowell jackets, McDonough and Eastwood transfer orders, and Sharrar civilian appointment remain archival priorities.
