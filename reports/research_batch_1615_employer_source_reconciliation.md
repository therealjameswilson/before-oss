# Batch 1615 — employer evidence and overlapping timelines

Reviewed December 13, 2026. This batch follows up on 13 personnel profiles whose older `verified_employer_found` labels did not satisfy the current employer policy. It adds two distinct newspaper and magazine jobs, revises ten existing affiliations in place, and retains the original citations and superseded decisions in the private database.

## Findings

- **Betty A. Lussier:** The [University of Maryland Archives](https://umdarchives.wordpress.com/2024/03/26/a-wild-woman-of-maryland/) names the Glenn L. Martin aircraft plant where she worked part time. The [CIA institutional account](https://www.cia.gov/stories/story/the-intrepid-woman-betty-ann-lussier/) corroborates aircraft-production work and separately describes her later Air Transport Auxiliary ferry service. The plant job is earlier employment, not her immediate affiliation; the [wartime procurement history](https://www.govinfo.gov/content/pkg/GOVPUB-D114-PURL-gpo88907/pdf/GOVPUB-D114-PURL-gpo88907.pdf#page=57) supports the historical company name, not a claim about her exact plant posting.
- **Christian J. Lambertsen:** The [biographical account](https://www.defensemedianetwork.com/stories/the-father-of-american-combat-swimming-dr-christian-lambertsen/) names Ohio Chemical and Manufacturing Company as his summer 1940 employer in Minneapolis. The [U.S. Army history](https://arsof-history.org/lambertsen/pdf/christian_lambertsen.pdf#page=3) independently corroborates the work. His subsequent University of Pennsylvania medical studies are a separate [internal note omitted]
- **Edward Cushing:** The [American Alpine Club memorial](https://publications.americanalpineclub.org/articles/12195713900/Edward-Cushing-1903-1956), [Ransom Center finding aid](https://norman.hrc.utexas.edu/fasearch/pdf/00602.pdf#page=235), and [historical music scholarship](https://bpb-ap-se2.wpmucdn.com/blogs.unimelb.edu.au/dist/6/184/files/2023/02/Context-48.06.Weitzer.pdf#page=2) support earlier jobs with *Town Topics* and the *Brooklyn Daily Eagle*. The older records for Columbia recording work and an unnamed New Canaan bookshop no longer claim that either was definitively his last civilian job. The two proposed last-job claims remain in the audit trail with their original citations.
- **Irvin W. Underhill:** The [Presbyterian Historical Society finding aid](https://pcusa.org/historical-society/collections/research-tools/guides-archival-collections/rg-418) and [biographical record](https://pcusa.org/media/57633/download?inline=#page=1) support Philadelphia Housing Authority employment at Richard Allen Homes from 1941 to 1951, overlapping wartime consulting. The evidence supports earlier civilian employment but not a departure from the authority to join OSS.
- **Helmut G. Callis, Frank L. Sweetser, Philip Bastedo, and Albert R. Materazzi:** The [contemporary 1943 journal](https://journals.sagepub.com/doi/abs/10.1177/000271624322600104) supports Callis's Michigan War Seminar research-associate affiliation but not an exact transfer date. [Densho](https://encyclopedia.densho.org/Frank%20L.%20Sweetser/) and [Berkeley's digitized War Relocation Authority study](https://digicoll.lib.berkeley.edu/record/182327/files/cubanc_35_2_01225262ta.pdf#page=4) support Sweetser's WRA and Navy chronology without resolving the OSS transition. The [civil-defense newsletter](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4000-4168bfdd914643793de90dfa2bd956e7/pdf/GOVPUB-PR32_4000-4168bfdd914643793de90dfa2bd956e7.pdf#page=4) does not name Bastedo's law firm. The [Army institutional history](https://history.army.mil/Portals/143/Images/Publications/ArmyHistoryMag/pdf/AH119.pdf#page=35) dates the formal Army Map Service to 1942; the chemist role reported for Materazzi in 1940 is not attributed to that subsequently formed agency.
- **Unnamed work:** The Biarritz resort and Flushing bookstore remain visible as qualified descriptions rather than links to apparently identified organizations. Merchant-marine affiliation and unnamed advertising or plumbing work do not become company assignments.

## Audited coverage

| Measure | Batch 1615 |
| --- | ---: |
| Indexed rows retained and linked | 23,978 / 23,978 (100%) |
| Active person entities | 23,930 |
| Confirmed or high-confidence identities | 7,905 |
| People with a logged attempt and documented source inspection | 23,930 / 23,930 (100%) |
| Logged attempts | 49,822 (+13) |
| People with confirmed/high published affiliations | 2,505 / 23,930 (10.4680%, +1) |
| Verified named employer or self-employment | 891 / 23,930 (3.7234%, +4) |
| Primarily requiring archival review | 9,467 |
| Personnel files digitized / examined | 11 / 8 |
| Commissioned / explicitly noncommissioned / unknown | 2,562 / 7,799 / 13,569 |
| Possible duplicate groups / conflict-flagged entities | 720 / 849 |
| Citation records / distinct source documents | 20,821 / 11,693 |

Overall claim confidence: **2,265 confirmed**, **8,915 high**, **7,005 medium**, **661 low**, **631 conflicting**, **14 unresolved**. The batch assigned 4 documented earlier employer, 4 temporal review, and 5 occupation-only outcomes. The [coverage JSON](research_coverage_batch_1615.json) records the full status distribution. A logged attempt or documented initial source inspection is not a terminal historical finding.

Among claim records for named employment or self-employment of active people (immediate, last civilian, or earlier; all publication statuses), **123 confirmed**, **1,262 high**, **418 medium**, **13 low**, **10 conflicting**, and **3 unresolved**. This is a claim count using the same employer-type predicate as analytics, not a person count. Identity status remains ambiguous for 4,118 profiles and unresolved for 9,977.

The [employer-label review](employer_status_review_batch_1615.json) fell from 55 to **42** profiles. All remaining labels lack a named employer affiliation under current analytics rules. These are leads for research, not evidence of unemployment or candidates for automatic reclassification.

## QA and resume

- All 13 printed name/rank positions were visually checked using rendered crops that excluded the service-number column. The [replay audit](audit_batch_1615_employer_source_reconciliation.json) records the amended and retired claim IDs, 29 new evidence links (8 from new claims, 21 on existing claims), successful independent replays, and out-of-scope data verified unchanged.
- All 122 Python tests and the automated [stratified data-integrity audit of 200 people](profile_audit_batch_1615.md) passed. The latter does not substitute for independent historical review or evidence of every requested stratum. Derived exports, research attempts, the NARA pull list, and the employer-label review CSV live in ignored the local archive.
- The local `/before-oss` production build generated 26,571 HTML pages with no type errors or warnings. The profile checker matched all 23,930 active and 11 former routes. All internal links resolved; 65,381 distinct external URLs were inventoried, not fetched individually. The protected-identifier audit found zero unexpected matches in 26,642 built artifacts.
- Nine [browser regressions](../site/tests/batch1615.spec.ts) passed across desktop, phone, and tablet. Five selected desktop axe checks (home, directory, oil-company category, a person profile, and analysis) passed with no serious or critical violations. This build was not deployed. The existing published [home page](https://therealjameswilson.github.io/before-oss/) and [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/) each returned HTTP 200.
