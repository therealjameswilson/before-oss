# Batch 1639: Student records, grant projects, and federal-register comparisons

This batch adds **19** documentary reviews and **nine** cited claims. Two publication decisions retire a less specific naval affiliation and its claim without deleting either from the audit trail. No original index row, grade, link, or archival examination flag changed.

- The [1943 Wellesley yearbook](https://archive.org/details/wellesleylegenda1943bost/page/n125/mode/2up) identifies **Janet C. Warren**, and a [1944 Dartmouth alumni notice](https://archive.dartmouthalumnimagazine.com/article/1944/8/1/1913) identifies the same Wellesley graduate in OSS service. The [indexed Janet Carolyn Warren profile](https://therealjameswilson.github.io/before-oss/people/c13d0727-a63f-52e1-89f1-d573971dfa58/) now records her education and cites her student circulation work. Neither was recorded as a civilian employer, and she still needs further employment research.
- The [1941–42](https://www.ascsa.edu.gr/archives/uploads/ASCSA_AR_61_1941-42.pdf#page=26) and [1942–43](https://www.ascsa.edu.gr/uploads/media/AR_62_1942-43_reduced.pdf#page=18) annual reports date the *Hesperia* indexing project and Alison Frantz’s departure for government service. The [Princeton account](https://paw.princeton.edu/article/through-archaeology-diplomacy-she-brought-america-and-greece-together) gives her full name, Mary Alison Frantz, and distinguishes the earlier university job from OSS. The [M A Frantz index profile](https://therealjameswilson.github.io/before-oss/people/eb8033c7-3161-5b98-bf1a-5d836b347867/) records the compensated indexing project as an affiliation, without assuming a staff employment relationship, and the earlier Princeton position as paid work. The same reports identify Rodney Young’s part of the project but do not settle his exact transfer sequence.
- The [National Archives account](https://text-message.blogs.archives.gov/2014/01/16/an-office-of-strategic-services-monuments-man-s-lane-faison/) identifies [Samson Lane Faison’s](https://therealjameswilson.github.io/before-oss/people/8f01ec1e-7a03-5d7b-8ebd-8144fdfd6d85/) naval flight-recognition and training assignment immediately before OSS. The profile preserves Williams College as his last documented civilian employer and adds the earlier Yale teaching appointment.
- Federal-register reviews corrected several misleading row alignments. Daniel E. Murphy is listed as Director of the Indian CCC, not as the General Production Supervisor on the adjacent line. The Indian Field Service’s Mary Stewart is listed as Superintendent of Indian Education, At Large, not Supervisor of Secondary Education. Eugene E. Crawford is listed at Willapa, not Turnbull. These are verified readings of the register, but without an identity bridge none of those posts has been assigned to the corresponding OSS file.

| Coverage measure | Count |
| --- | ---: |
| Printed index rows linked | 23,978 of 23,978 |
| Active people with a saved source inspection and attempt | 23,929 of 23,929 |
| Logged research attempts | 50,182 |
| People with verified employer evidence | 941 (3.9325%) |
| People with verified affiliation evidence | 2,541 (10.6189%) |
| Profiles primarily needing archival review | 9,460 |
| Profiles with original personnel-file material examined | 9 |

The [coverage tables](research_coverage.md) distinguish a documented attempt from verified work. The archival-review coverage line in those tables counts profiles **assessed for archival review**, not original files examined.

### Document provenance

- Wellesley College’s *Legenda*, 1943: printed pp. 122 and 139, PDF images 126 and 143. SHA-256 `ac8ecc3484ffe3b3910bc34d5dac05c44747165703d10d5072b25a8722ff76d6`. The index uses the names and dates, not the home addresses or portraits printed in the yearbook.
- American School of Classical Studies at Athens: sixty-first report p. 44 (PDF image 26); sixty-second report p. 33 (PDF image 18). The reports distinguish the start of the indexing work, compensation earmarked for the project, and the two collaborators’ departures for government service.
- The 1940, 1941, and 1942 Civil Service Commission editions are the same original scans described in [Batch 1636](release_batch_1636.md). Printed page numbers and PDF image numbers are recorded separately.

Two independent replays yielded matching logical records after the supersession decisions. The source and linkage tables, personnel classifications, and archival-file review flags remained protected throughout.

### Release checks

- The Python suite reported 1,887 tests, including one skip. The [200-profile stratified audit](profile_audit.md) passed all seven integrity checks.
- The project-path build generated 26,604 pages. The profile check matched 23,929 static profiles to their 26 public data shards and checked 12 redirects from former profile routes.
- The bounded Playwright suite passed 81 checks across desktop, phone, and tablet, including 30 axe tests and 12 new profile regression checks.
- All internal links in 26,604 HTML files resolved. The external-link inventory contains 65,553 distinct URLs; this run did not re-fetch the entire inventory.
- The built-site identifier scan found zero unexpected matches for full private service numbers across 26,676 artifacts. All 67 assets matched the digests in the public build manifest, whose SHA-256 is `4639cba4c9c8d5bd6de7ad7ac8b1267adf131a3028bb97d84176593fd7c6cd68`.
