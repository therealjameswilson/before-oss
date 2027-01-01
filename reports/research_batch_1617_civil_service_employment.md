# Batch 1617 — when government service was also civilian employment

Reviewed December 13, 2026. This batch adds 17 source-specific employment reviews for 12 personnel. It leaves their affiliation types, dates, civilian-last and immediate-pre-OSS flags, identities, and immutable index rows intact. The 11-person increase in verified employer coverage is from this reviewed classification change, not 11 newly discovered organizations.

## Rule and evidence

Migration 012 adds a private employment review linked to an exact government affiliation and an already published claim/source pair. The review stores an explicit basis and a short evidence paraphrase. The source link must actually support that claim. The public projection and SQL reports count the new evidence only when the named role and its source remain eligible, and remove it from the count if the claim or source is downgraded. The migration does not automatically promote a single existing government assignment. A military detail, association, cover role, or the mere presence of an agency name still does not qualify.

Public affiliation data expose `civilian_employment_basis` (explicit civilian employment, salary or civil-service grade, or documented staff appointment), `civilian_employment_claim_id`, `civilian_employment_source_id`, and the project-authored `civilian_employment_evidence` paraphrase. Blank or absent values mean no eligible positive review, not that the assignment was unpaid. Private review metadata are not exported to the site.

- **Herbert B. Sholar and Myron Shpur:** A wartime board names Sholar as a civilian Air Staff analyst before enlistment. The neighboring same-name filing remains unresolved and did not inherit the employment review. Shpur's obituary expressly identifies civilian War Department work before active duty but does not name his office or specific duties. [OSS review board, item LV](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=56) · [Shpur obituary](https://www.washingtonpost.com/archive/local/1995/06/01/psychoanalyst-leslie-schaffer-dies-at-age-69/3ee0eca3-4d16-49de-b4a3-2bc28e5337c8/)
- **Robert R. Nathan, George F. Bogardus, and Edwin M. Martin:** Nathan recounts salaried Commerce and Pennsylvania relief-board jobs before mobilization; he was already in the employer count for his Wharton work. Bogardus's interview names his salaried USDA Food Stamp Plan work. Martin's transcript identifies Central Statistical Board, Bureau of Labor Statistics, and War Production Board civil-service posts. The direct transcript link now supports the latter three reviews, without depending on a catalogue URL that returned 403 to the previous link check. [Nathan interview, pp. 7–10](https://www.trumanlibrary.gov/library/oral-histories/nathanrr) · [Bogardus interview, p. 5](https://adst.org/OH%20TOCs/Bogardus%2C%20George.toc.pdf#page=5) · [Library of Congress Martin transcript, PDF pp. 6–10, 14](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004mar10/2004mar10.pdf#page=6)
- **Betty Carp and Virginia Hall:** Carp's contemporary U.S. mission staff notice and Hall's 1931 consular clerk appointment establish civilian diplomatic-post work. Neither settles the outstanding wartime transition dates. Hall's newspaper cover and irregular London embassy work were not promoted as verified employment. [Foreign Service Journal, March 1940, p. 161](https://afsa.org/sites/default/files/fsj-1940-03-march_0.pdf#page=47) · [CIA institutional history, PDF p. 11](https://www.cia.gov/resources/csi/static/7851e16f9e100b6f9cc4ef002028ce2f/Office-of-Strategic-Services.pdf#page=11)
- **Leonard C. Meeker and Robert H. McWilliams:** Meeker's first-person reminiscence distinguishes two staff-lawyer jobs with Treasury and the Solicitor General from later Army/OSS service. The federal judicial biography documents McWilliams's Denver deputy prosecutor appointment before the wartime naval intelligence and Army sequence. The current review does not claim that his naval intelligence role was also civilian employment. [Amherst College memoir excerpt](https://www.amherst.edu/news/magazine/in_memory/1937/leonardmeeker) · [Federal Judicial Center career record](https://www.fjc.gov/history/judges/mcwilliams-robert-hugh-jr)
- **John R. Milodragovich, Charles Siragusa, and Evelle J. Younger:** An archived newspaper identifies Milodragovich's summer Forest Service employment beginning in 1936. The DEA Museum account distinguishes Siragusa's INS and narcotics bureau positions from military service. Younger describes working for the FBI and taking military leave; his Army Counter Intelligence Corps assignment remains the immediate pre-OSS affiliation. [Forest Service history clipping, PDF p. 3](https://ppolinks.com/forestservicemuseum/2005_33_180.pdf#page=3) · [DEA Museum transcript, p. 17](https://museum.dea.gov/sites/default/files/2021-09/Standing%20in%20the%20Shadows%2010152014--Accessible.pdf#page=17) · [UCLA interview with Younger](https://static.library.ucla.edu/oralhistory/text/submasters/21198-zz0008zbqw-4-submaster.html)

## Coverage

| Measure | Batch 1617 |
| --- | ---: |
| Printed index rows retained and linked | 23,978 / 23,978 |
| Active person entities | 23,930 |
| Confirmed or high-confidence identities | 7,905 |
| People with a recorded source inspection | 23,930 / 23,930 |
| Logged attempts | 49,842 (+12) |
| People with confirmed/high published affiliations | 2,505 / 23,930 (10.4680%) |
| People with verified named employment or self-employment | 904 / 23,930 (3.7777%, +11) |
| Primarily requiring archival review | 9,470 |
| Personnel files digitized / examined | 11 / 8 |
| Commissioned / explicitly noncommissioned / unknown | 2,562 / 7,799 / 13,569 |
| Possible duplicate groups / conflict-flagged entities | 720 / 849 |
| Citation records / distinct source documents | 20,870 / 11,734 |

There are 532 government-assignment rows; only the 17 individually reviewed roles gained the employment designation. Four reviewed people still have temporal or archival questions; their existing statuses were not upgraded to imply that research is finished. The other eight retain seven verified-employer and one documented-earlier-employer labels. The [legacy label audit](employer_status_review_batch_1617.json) has 27 remaining exceptions, down from 34. These are not evidence of unemployment.

Overall claim counts remain unchanged from Batch 1616: 2,265 confirmed, 8,925 high, 7,008 medium, 661 low, 631 conflicting, and 14 unresolved. Under the new employer predicate, the claim-record slice for named employment or self-employment (all publication statuses, active people) is **124 confirmed, 1,285 high, 418 medium, 13 low, 10 conflicting, and 3 unresolved**. The code did not create or upgrade claim confidence to change these totals. See the [complete status counts](research_coverage_batch_1617.json).

## QA and resume

- The 12 filing positions were visually checked with name/rank crops that excluded the service-number column. The [independent replay audit](audit_batch_1617_civil_service_employment.json) records 12 attempts, 15 added citation records and six new links to older claims. A repeat replay produced identical decisions; previously stored claims, affiliations and out-of-scope research were unchanged. Foreign-key and integrity checks passed.
- All 127 tests in the runnable local suite passed, including the new tests for refusing military or misattributed claims and failing closed when evidence is downgraded. The [200-profile automated audit](profile_audit_batch_1617.md) passed its data-integrity checks. Private derived files, the pull list and the 17-row review export are in ignored the local archive.
- The reproducible Batch 1616 temporary site build and Batch 1615 temporary public-data snapshot were removed to free disk space. Both batches' databases, evidence, private exports, and QA were retained.
- The local Pages-path type check and render produced 26,577 HTML pages. The initial post-render asset copy hit the disk-space limit; after freeing space, copied assets were checked byte for byte (69 total). The final artifact passed the 23,930 active / 11 former profile route and shard check, internal link check, and sensitive-identifier scan (26,648 artifacts, zero unexpected matches). The link checker inventoried 65,408 external URLs; it did not fetch them all.
- All nine targeted browser tests and five selected desktop axe checks passed. Browser assertions covered the cited employment badge, the unchanged military pathway, and the unresolved duplicate that must not inherit an employment finding. Nothing was pushed or deployed.
