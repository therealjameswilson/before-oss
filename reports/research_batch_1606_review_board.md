# Batch 1606: First document-led review-board cohort

December 13, 2026. Reopened ten exact printed filings in ten boxes, selected by the wartime OSS review-board papers and earlier research outcomes. Verified original names and ranks in cropped images of the pinned NARA index; the crops do not contain protected fields. Reviewed the public searchable text of the Hoover reports. The repository's direct file request returned HTTP 403, so it was not retried or circumvented and the report scans were not visually rechecked in this batch. Compared the relevant protected fields privately without retaining the values in this report or the evidence bundle. No original individual personnel jacket was opened.

- **Waldemar B. Campbell:** The [1944 OSS board](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=12) names University of Wisconsin teaching. The [State Department occupational memorial](https://2001-2009.state.gov/documents/organization/62775.pdf#page=42) independently identifies wartime OSS service and dates his separate Howard University teaching after the war. No precise prewar campus, appointment dates, or direct transfer are asserted.
- **Donald M. Leith:** The [October 1934 Phillips Academy newspaper](https://pdf.phillipian.net/1934/10061934.pdf#page=1) confirms his return to the Andover history staff after an earlier teaching spell. The [board report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=12) names Phillips Academy and reports July 1943 OSS entry; an [April 1944 dispatch](https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf#page=111) corroborates the Algiers–Italy sequence. No evidence proves uninterrupted teaching through recruitment.
- **Franko M. Nicotri:** The [board companion report](https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=30) gives the spelling Frank Nicotel. Its protected field uniquely agrees with the index and the Army's Franco Mario Nicotri; the [1942 copyright catalog](https://upload.wikimedia.org/wikipedia/commons/d/d4/Catalog_of_Copyright_Entries_1942_Books_New_Series_Vol_39_Pt_1_For_the_Year_1942_%28IA_catalogofcopyrig391li%29.pdf#page=200) corroborates the Franco byline. The board identifies the language department of a school it calls Essex College, not [the county college founded in 1966](https://www.essex.edu/our-history/). Advice on Italian documents for Prudential is a separate affiliation, not proof of pay.
- **Egidio Clemente:** [A biographical chronology](https://hrcak.srce.hr/file/371153#page=5) places printing work at Italian Labor Publishing Company in 1939–1940, distinct from the newspaper employer already in the database. [His archived oral history](https://findingaids.library.nyu.edu/tamwag/oh_002/contents/aspace_ref1602/) corroborates his federation secretaryship; the chronology and [a scholarly account citing another interview](https://hrcak.srce.hr/file/371290#page=25) give 1939 and 1937 as competing end dates. No compensation for federation work is assumed.
- **Occupation only:** The board reports paid translating by **Costanzo Forcione**, but does not name the religious organization. **Samuel Prete** appears as counsel in a [1940 Michigan opinion](https://www.casemine.com/judgement/us/5914a355add7b049346a7263), corroborating the Detroit attorney role. That does not prove that his co-counsel was his employer. **Mario Semolich's** Palmer House employer was already documented; the companion text was reviewed without duplicating it.
- **Not verified:** Two versions of **Salvatore Principato's** interview name the Amalgamated Clothing Workers of America, but use a protected identifier matching a different filing. **Philip G. Lovell Sr.'s** [documented connection with Wellington Sears](https://www.eisenhowerlibrary.gov/sites/default/files/finding-aids/pdf/world-warii-participants-and-contemporaries.pdf#page=97) cannot safely be attached to this indexed lieutenant colonel while the board's protected field disagrees. Both claims are visibly disputed and excluded from verified totals. The civilian P-5 **Jamesm A Barnes** filing is not reassigned to the board's naval officer.

| Measure | Count |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with nonplanned attempts and source inspection | 23,930 / 23,930 |
| Recorded research attempts | 49,697 |
| Profiles with verified employer or verified self-employment | 875 (3.6565%) |
| Profiles with verified affiliation | 2,450 (10.2382%) |
| Profiles primarily requiring archival review | 9,497 |
| Personnel jackets marked digitized / actually examined | 11 / 8 |
| Unresolved identities | 10,008 |
| Possible duplicate groups / conflict-flagged profiles | 720 / 845 |
| Commissioned classification categories / other categories | 2,407 / 21,523 |
| Positive commissioned flag / no positive flag (includes unknown) | 2,556 / 21,374 |
| Citation rows / unique sources | 20,522 / 11,473 |
| Claim-source links | 50,560 |

Commissioned categories and flag are separately stored. The difference of 149 was already present in the baseline: 138 foreign or Allied, ten unknown-category and one enlisted-category profile also carry the flag. The last eleven need individual reconciliation, not a bulk rewrite. The private `commissioned_flag_review.csv` lists their 13 source filings without protected identifiers. This batch changed neither commissioned total. The private archival pull list contains 23,382 rows.

Batch dispositions: **4 documented earlier employer, 1 already verified employer, 2 occupation only, 2 conflicts, and 1 identity review**. Employment/self-employment claim counts, including unnamed work: **129 confirmed, 1,347 high, 580 medium, 22 low, 3 unresolved, 11 conflicting**. See the [coverage report](research_coverage.md) for full status and all-claim counts. The three newly counted people are Campbell, Leith, and Nicotri; Clemente was already counted.

## Resume

For public assets, run `python3 -m scripts.stage_public_snapshot --database "$CHECKPOINT" --directory "$EMPTY_STAGE"` on the closed checkpoint. Continue with the next documentary queue. See [public build QA](browser_qa_batch_1606.md) for release status.
