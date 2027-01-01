# Batch 1608: Civilian workplaces and military postings

December 13, 2026. Reopened 13 people in 13 printed filings. Visually confirmed the indexed names and ranks in crops of the pinned NARA PDF that stop before the serial column. Compared protected fields privately where both records allowed it. The Hoover interviews were consulted in their public searchable text, not as rechecked scans. The FCC history was read in an indexed reproduction; the direct mirror denied access. No original individual personnel jacket was opened.

## Findings

- **Arthur Mathieu — Federal Communications Commission.** The [OSS review board, entry XLIII](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=13) names the FCC as civilian employment. The [FBIS history](https://www.scribd.com/document/841575321/Httpswww-cia-GovreadingroomsitesdefaultfilesFBIS-History-Part1-0-PDF) independently identifies Mathieu among FCC broadcast-monitoring staff who came from the Princeton Listening Center. [Dan de Wit's archival research](https://kclpure.kcl.ac.uk/ws/portalfiles/portal/393093608/2026_de_Wit_Daniel_19080222_ethesis.pdf#page=158) corroborates the captain rank and OSS connection in Italy under the given-name variant Arturo. The Listening Center is a separate professional affiliation, not established employment.
- **Philip A. Mangano — U.S. Department of State.** The [board, entry XXXVI](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=11) describes Inter-American program work before the OSS appointment and a roughly concurrent Navy commission. The [Department's historical record](https://history.state.gov/historicaldocuments/frus1949v04/d345) independently identifies the exact full initialized name in postwar work on Italian affairs; that supports the professional identification but does not date earlier employment. The printed `Lt` does not specify a branch. The Navy classification is an evidence-based person annotation, not a transcription change.
- **William A. McCaughlin — P. Lorillard Company.** The [board, entry LXVII](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=18) gives the variant McCauslin and reports previous sales work for Lorillard Tobacco Company. The initialized given names and protected field uniquely agree with the indexed filer. The [FTC record](https://www.govinfo.gov/content/pkg/FR-1950-07-21/pdf/FR-1950-07-21.pdf#page=11) supports the historical corporate name and does not itself identify the employee. The board separately names the North African Army replacement center as the direct predecessor, not as a civilian employer.
- **Military pathways.** The [interviews on PDF pp. 13–15](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=13) document officer training for Arthur H. Burdick Jr. at Fort Monmouth, Donato A. F. Petrucelli in Field Artillery, Robert J. Hoff at Camp Hood, and Donald M. Soliday at Fort Benning. These are not asserted as their immediate predecessors. [PDF p. 18](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=18) records Arthur P. Sweet's direct transfer from a North African replacement depot, Parnell P. Glass's earlier artillery training, and Manuel T. Jiminez's Army entry. The North African depot category does not imply Sweet and McCaughlin were at the same exact facility.
- **Occupations with no named employer.** Petrucelli practiced law; Soliday worked as a bank clerk; Howard J. Olson worked as a post-office clerk. No payroll employer, bank, postal jurisdiction, or self-employment was inferred. Hoff's unnamed bus company and Sweet's book-industry work were already recorded.
- **Withheld for identity review.** The Navy ensign Leonard Davis's reported Coast Guard and Abercrombie & Fitch work cannot safely be assigned to the unnumbered Leonard R. Davis filing. The filing says only `Lt`, so the prior inferred Army category was removed while retaining the positive commissioned flag. The ungraded, unnumbered Walter Taylor filing cannot yet be linked to the Marine and anthropologist Walter Willard Taylor Jr. No affiliations were attached to either filing.

## Counts and validation

| Measure | Count |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with an initial source inspection | 23,930 / 23,930 |
| Recorded research attempts | 49,724 |
| Verified employer or self-employment | 880 / 23,930 (3.6774%) |
| Verified affiliation | 2,462 / 23,930 (10.2883%) |
| Primarily requiring archival review | 9,490 |
| Personnel files marked digitized / actually examined | 11 / 8 |
| Unresolved identities | 9,998 |
| Possible duplicate groups / conflict-flagged profiles | 720 / 845 |
| Commissioned categories / all other categories | 2,411 / 21,519 |
| Positive commissioned flag / all others (including unknown) | 2,559 / 21,371 |
| Citation records / unique documents | 20,598 / 11,526 |
| Claim-source links | 50,639 |

The batch added 13 attempts, 16 affiliations, 16 claims, 27 citation records, and 43 claim-source links. Dispositions: three earlier employer, five occupation only, two identity review, two temporal review, and one archival review. No new last civilian employer was asserted. The employment/self-employment claim totals, including unnamed work, are 133 confirmed, 1,350 high, 580 medium, 22 low, three unresolved, and 11 conflicting. See the [coverage report](research_coverage.md) for all status and claim counts. A logged inspection is not a completed prehistory.

The [two-copy replay audit](audit_batch_1608_documentary_pathways.json) verifies unchanged index fields and link keys and checks eight tables outside this cohort. The final checkpoint corrects the thesis citation to its exact title and author. Ninety-six Python tests passed, including four new checks for evidence boundaries; the 200-profile structural audit passed all seven checks. The regenerated public snapshot has 23,930 unique profiles and 23,978 printed-row links. All 26 compressed profile shards match their plain versions, the 13 cohort profiles have the expected claim boundaries, and a scan of 69 public assets found no unexpected full service identifiers. A full HTML build and deployment were not run for this batch.

To make room for the regenerated data, only the reproducible temporary Batch 1607 HTML build and the superseded Batch 1608 draft public export were removed. The SQLite checkpoints, reports, and evidence were retained.

## Resume

To regenerate public data, run `python3 -m scripts.stage_public_snapshot --database "$CHECKPOINT" --directory "$EMPTY_STAGE"`. The next interview cohort prioritizes a Beirut teaching lead and unresolved filings.
