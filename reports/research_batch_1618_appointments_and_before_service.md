# Batch 1618 — appointments and earlier work

December 13, 2026. Re-examined 13 profiles, added nine affiliations and 13 source-specific civilian-employment determinations, and corrected three chronologies. Eight more people have verified named employment. A documented earlier job is not necessarily the last civilian employer or the immediate predecessor to OSS.

## Findings

- **Campisi:** An FBI memorandum records employment in 1941–46 and military leave in 1944–46 while serving with OSS. The FBI remains the last documented civilian employer; the evidence does not establish a direct transfer. The earlier immediacy claim was retired, with citations preserved. [NARA 104-10061-10315](https://www.archives.gov/files/research/jfk/releases/2022/104-10061-10315.pdf)
- **Cortright:** His Navy separation form names February–September 1942 civilian employment as a radio engineer with the Bureau of Ships. [Library of Virginia](https://www.fromthepage.com/lva/world-war-ii-separation-notices-navy/work-1142097-015-132-001/display/35757084)
- **Downes:** Earlier teaching was at the school then called **Roxbury School**. “Cheshire Academy” is retained as found in the Yale finding aid. Two other schools are unnamed and none is classified as immediate. [Yale, PDF p. 4](https://ead-pdfs-new.library.yale.edu/3895.pdf#page=4) · [Period advertisement](https://www.usmodernist.org/HG/HG-1922-11.pdf#page=35)
- **Daniel F. Margolies:** A contemporary Senate roster documents counsel work on the La Follette subcommittee. The preceding **Daniel P.** filing did not inherit this evidence. A prior RFC finding-aid URL returned 404 and did not support a new employment review. [Senate roster](https://www.govinfo.gov/content/pkg/SERIALSET-10231_00_00-002-0046-0003/pdf/SERIALSET-10231_00_00-002-0046-0003.pdf#page=2) · [Harvard Law obituary](https://hls.harvard.edu/today/memoriam-summer-2000/)
- **Richard S. Salant:** Added a committee staff role and corroborated government employment. Sources disagree on whether his National Labor Relations Board job ended in 1939 or 1941; the record preserves the 1938 start but leaves the end date open. **William Aaron Salant:** Confirmed separate Federal Reserve and White House staff jobs. A reported price-control role stays qualified because the precise appointment and agency are not established; NARA dates the OPA to August 1941 after distinct precursors. Neither filing inherited the other's work. [Broadcasting, p. 22](https://www.worldradiohistory.com/Archive-BC/BC-1955/1955-10-24-BC.pdf#page=22) · [Truman Library, box 6](https://www.trumanlibrary.gov/library/personal-papers/william-salant-papers) · [NARA RG 188](https://www.archives.gov/research/guide-fed-records/groups/188.html)
- **Marlin, Schlesinger, and Weatherby:** Verified civilian Farm Security Administration, Office of Facts and Figures/Office of War Information, and vice-consular roles. The later Dublin assignment for Marlin remains qualified and neither Weatherby posting is inferred to be an immediate transfer. [Irish archival note 4](https://www.difp.ie/volume-8/1946/letter-walshe-to-boland/4232/) · [Schlesinger account](https://znaci.org/00001/294.pdf#page=70) · [Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1941-07-july_0.pdf#page=38)
- **Anzbock, Cacavias, Waller, and Baldwin:** Three civilian occupations for Anzbock are documented without organization names. A 1950s Cacavias lead did not bridge index spellings or dates, Waller's State Department reference did not establish employment, and Baldwin's Fullerton record requires archival follow-up. [Anzbock biography](https://mountaintroops.lbg.ac.at/bio/rudolf-anzbock/) · [Mercer oral history](https://faculty.mercer.edu/davis_da/southernfood/NuWay.html) · [Waller interview](https://commons.wikimedia.org/wiki/File:Studies_in_Intelligence_-_An_Interview_With_John_H._Waller.pdf)

## Coverage

| Measure | Batch 1618 |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active person entities | 23,930 |
| Confirmed/high-confidence identities | 7,905 |
| People with recorded source inspections | 23,930 / 23,930 |
| Logged research attempts | 49,855 (+13) |
| People with confirmed/high published affiliations | 2,505 / 23,930 (10.4680%) |
| People with verified named employment or self-employment | 912 / 23,930 (3.8111%, +8) |
| Primarily requiring archival review | 9,473 (+3) |
| Files digitized / examined | 11 / 8 |
| Commissioned / explicitly noncommissioned / unknown | 2,562 / 7,799 / 13,569 |
| Possible duplicate groups / conflict-flagged people | 720 / 849 |
| Citation records / distinct source documents | 20,913 / 11,763 |

Updated statuses: nine verified-employer, one occupation-only, three primarily archival. Fifteen legacy employer-label exceptions remain, down from 27. The named-employer claim subset (active people, all publication statuses) has 126 confirmed, 1,301 high, 421 medium, 13 low, 10 conflicting and three unresolved claims. See [complete claim and research-status counts](research_coverage_batch_1618.json). A recorded inspection does not mean a person's pre-history is complete.

## Audit and resume

The 13 index positions were checked using visual crops that exclude service numbers. The [replay audit](audit_batch_1618_appointments_and_before_service.json) attests to nine new claims and affiliations, four organizations, 43 citation records, 26 support links to new claims and 16 links to existing claims. Two independent replays agreed and repeated application was idempotent. Index fields and previously recorded citation links were preserved. Private exports and all 30 adjudicated employment reviews are in ignored the local archive.

All 130 Python tests and the [automated integrity audit of 200 profiles](profile_audit_batch_1618.md) passed. These checks are not a historical completion audit and do not infer gender from names.

The Pages-path Astro build and TypeScript checks passed with 26,581 rendered pages. QA checked 23,930 active profile routes in 26 public shards, 11 former-profile routes, and all internal links. The checker inventoried 65,421 external URLs; it did not fetch them all. All 69 generated public assets were copied and verified byte for byte; the final sensitive-identifier scan covered 26,652 files with no unexpected matches. Nine targeted browser tests (desktop, phone, tablet) and five desktop axe tests passed. The first build and first browser report writes ran out of disk space; the discarded files were reproducible scratch replays, an incomplete build, and an older public-data snapshot. The archived databases and private exports were retained. Nothing was deployed.

```sh
python3 -m scripts.replay_batch1618 --help
python3 -m scripts.stage_public_snapshot --help
python3 -m scripts.export_employer_status_review --help
```

## Leads inspected for the next batch (not imported)

- **Donald Barr, box 38:** The FBI's released biographical account puts roughly 18 months of writing between college and Army service, followed by an interpreter assignment before OSS. It does not name a writing employer, establish paid self-employment, or name an Army unit. The Columbia Review editor role described by the student society is evidence of college activity, not salary. Identify the exact unit from personnel or separation records; do not apply these findings to a neighboring name or expand the portfolio using postwar teaching or editing. [FBI release, PDF p. 67](https://vault.fbi.gov/donald-barr/donald-barr-part-01-final#page=67) · [Society profile with alumni-magazine excerpt](https://www.philolexian.foundation/members/barr-donald-cc-1941/)
- **Peter J. Ortiz, box 577:** The Marine Corps historical monograph says he sought film advisory work after leaving the Foreign Legion in 1938; the newer Marine Corps history says he arrived in 1937 and had limited successes. A separate investigator reports prewar technical work, but supplies no studio name. Keep the date discrepancy visible; an attempted career is not a named employer, and postwar film credits cannot fill the prewar gap. Check contemporary production records before assigning a studio. [Marine Corps monograph, printed p. 41](https://www.govinfo.gov/content/pkg/GOVPUB-D214-PURL-gpo66817/pdf/GOVPUB-D214-PURL-gpo66817.pdf) · [Marine Corps University Press, ch. 21](https://www.usmcu.edu/Outreach/Marine-Corps-University-Press/Books-by-topic/MCUP-Titles-A-Z/Always-Faithful/Always-Faithful-Chapter-21/) · [California Military Museum](https://www.militarymuseum.org/Ortiz.html)
- **Sigurd M. Baro, box 38 (index 24:5):** The Army roster corroborates Company A, 99th Infantry. A checksum- and count-verified enlistment bulk scan matched his full name and unique service identifier, recording August 10, 1942 and civilian occupation code 678, semiskilled machine-shop or related work. Neither source names a firm or dates the OSS transfer. Code 678 is from the civilian list, not the unrelated military specialty list. [Denver Public Library roster, PDF p. 35](https://history.denverlibrary.org/sites/history/files/10th-Mountain-Division-Name-Index.pdf#page=35) · [NARA enlistment data, record ordinal 3,400,968](https://catalog.archives.gov/id/1263923) · [Civilian code list, p. 12](https://80thdivision.com/pdfs/WWII_MCO-CivilianCodeList-Sorted_Number.pdf#page=12)
