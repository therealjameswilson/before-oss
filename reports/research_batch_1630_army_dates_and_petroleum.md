# Batch 1630: Army date verification and petroleum follow-up

Completed December 16, 2026, local time. National Archives [technical documentation, images 45–46](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf#page=45) defines the fixed-width enlistment field as **day/month/year** for ordinary and Reserve cards. This date is a dated observation, not a civilian employment start or end date or an OSS assignment.

The targeted date audit scanned **5,239** original-corpus candidate links with agreeing names and confirmed or high-confidence indexed identities. It looked for reversed explicit dates in visible Army-cited claims and associated source fields. Twelve cases warranted review. Ten contained an erroneous date or a contradiction. The Carmine Tarallo and Mario Tarantino claims already state and explain their correct dates; they deliberately mention the incorrect alternatives and were left unchanged. This pattern audit does not establish that every historical date or every differently formatted citation has been verified.

| Indexed person | Superseded date | Correct Army observation |
| --- | --- | --- |
| Richard C. Brooks | April 5, 1942 | May 4, 1942 |
| Walter M. Cuddy Jr. | May 11, 1943 | November 5, 1943 |
| John P. Dalberg | August 7, 1943 | July 8, 1943 |
| James M. Davis | March 1, 1942 | January 3, 1942 |
| Russell R. Davis | August 7, 1941 | July 8, 1941 |
| Robert W. Davy | April 5, 1942 | May 4, 1942 (Reserve Corps entry) |
| Linard F. Day | February 4, 1942 | April 2, 1942 |
| Paul W. Day | September 4, 1943 | April 9, 1943 |
| Homer A. Harrison | March 12, 1942 | December 3, 1942 |
| Fraser R. Stokes | June 7, 1943 in claim text | July 6, 1943 |

The comparison reverified every scoped filing against the original 9,200,232-record Army bulk file and replayed the evidence on two independent copies. Superseded claims and complete original citations remain in SQLite, without presenting those dates as live findings. In Harrison's case the corrected observation follows OSS formation and is qualified accordingly. Stokes's underlying code **101** represents bookkeeping and cashier work in [NARA's code list, image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171); an older identification note mentioned an acting category inconsistently and is not carried forward publicly.

## Petroleum cases

All eight leads in the prior petroleum queue received a new outcome, including Dalberg. Three profiles changed materially: Dalberg's date was corrected; Carlos W. Boettger's refining category remains visible, but is now qualified because his OSS entry and the dates of the work are not established; Vernon F. Rich's checked [code 920](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) is published as a qualified petroleum-production category. Rich's printed French note is not interpreted as nationality, an Army assignment or employer. The other five files retain their missing employer or identity dispositions.

- Lefty J. Cheramie's [boat-business history](https://lsu.edu/ces/publications/2004/2004-050_Final_Report.pdf#page=91) starts in 1947. The account of later deliveries to Humble sites does not show that Humble employed him before OSS.
- The [1959 Alabama hearing transcript](https://ogb.state.al.us/Home/DownloadFTSDocument/?fileName=1959-10-16+BD.pdf&path=Transcripts#page=1) names a Lee E. Kizer as Jett Drilling's representative, not as a pre-OSS employee. The [1942 Texas A&M notice](https://newspaper.library.tamu.edu/lccn/sn84009780/1942-06-15/ed-1/seq-2.pdf#page=1) instead names Curtis A. Kizer.
- The [Michigan production table](https://www.michigan.gov/-/media/Project/Websites/egle/Documents/Programs/GRMD/Catalog/12/Oil-Production-1950-Part4opt.pdf?rev=2c289b0cb9b04fd59adafaeb3fcc2abf#page=15) associates Pure Oil with a Carney–Dalberg lease, not the indexed John P. Dalberg as an employee. Boettger's family obituary describes another person's work, not his. Henry C. Hackett's differently aged physician namesake and Frank F. Fiore Jr.'s still ambiguous match do not support employer attributions. Bowden Sherrod's May 1942 category indicates petroleum production but identifies no company.

**Coverage:** 23,978 source rows, all linked, and 23,929 active profiles, all with a documented attempt. The checkpoint contains **50,027** attempts, including **17** in this batch; **926** people still have verified employment or self-employment (3.8698%). The stricter timing dispositions reduce confirmed or high-confidence affiliation coverage from 2,523 to **2,521**. **9,469** mostly need archival review; **eight** indexed files have been examined. No new oil-company membership or named employer was added. See the [coverage counts](research_coverage_batch_1630.json) and [replay audit](audit_batch_1630.json).

Release QA: 200 sampled profiles passed seven audit criteria; the Astro project-base build generated 26,596 HTML routes; internal links and direct profile consistency passed. The external-link inventory contains 65,501 URLs and is not an external-link availability check. Three date parser tests and 81 Playwright tests passed across desktop, tablet, and phone. The built-tree identifier audit covered 26,668 artifacts with no unexpected full-number matches. The next targeted source queue distinguishes locating a source from reading an entry or confirming an employer.

GitHub Pages deployed successfully. See the [live release verification](release_batch_1630_live.md) for the immutable commit, manifest hash, and scope of the deployed checks.
