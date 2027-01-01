# Batch 1607: Earlier employers and wartime rank

December 13, 2026. Reviewed 14 profiles across 16 separate printed positions. The original NARA rows were checked in cropped page images with the identifier column excluded. The research used the public searchable text of the 1944 OSS board, institutional records, and historical newspapers. The Hoover scan was not visually rechecked: its direct file request was blocked in the preceding batch. No individual personnel jacket was opened.

## Findings

- **Frederick Faxo Fales:** The [wartime board, entry XXXV](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=11) reports that Fales taught Romance languages at New York University. The [March 8, 1946 Daily Iowan, p. 3](https://dailyiowan.lib.uiowa.edu/DI/1946/di1946-03-08.pdf#page=3) independently describes his wartime leave from NYU. This supports NYU as an earlier employer without making a direct-transfer or final-civilian-role claim. Frederick S. Fales of Socony Vacuum is a different person.
- **Emery C. Jacobsen:** The [wartime board, PDF p. 19](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=19) names the Santa Fe Railroad, where he worked as a clerk, and separately describes Army engineer basic training at Fort Belvoir before his OSS assignment. The protected identifier was compared privately and agrees with the indexed row. The [Library of Congress period caption](https://www.loc.gov/pictures/item/2004677875/) supports the historical railroad name. No railroad work location, employment dates, or immediate-transfer claim is recorded.
- **Robert M. Braggins:** [Nuremberg exhibit USA-879](https://biotech.law.lsu.edu/Books/blue/pdf/NT_Vol-XXXIII.pdf#page=602) identifies an OSS lieutenant in the U.S. Naval Reserve. The printed row is unchanged; the classification now says naval officer. The record does not establish an earlier employer.
- **Guysbert B. Vroom Jr.:** A [1941 notice](https://newspaperarchive.com/bath-independent-mar-13-1941-p-4/) places the son at Fort Devens; a [1944 Army notice](https://newspaperarchive.com/bath-independent-jan-13-1944-p-7/) and [congressional roster](https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7.pdf#page=95) support his Army branch. A senior naval officer and attendance at Princeton do not establish his military branch or a civilian employer.
- **Clark MacGregor:** The [Nixon Library biography, PDF p. 18](https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/contested/contested_box_34/Contested-34-09.pdf#page=18) describes enlistment, OSS duty, and a later battlefield commission. The sergeant filing and positive commissioned flag describe different stages; neither was changed.
- **Withheld:** Anthony Turano's [OSS memo](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=133) establishes an officer rank but not the parent service. Garibaldi Martellacci's uncertain interview identifier was not treated as an exact match. Unnamed law-office work and uncertain career leads were not counted as named employers. Both printed occurrences of each Eisemann and Newman name remain recoverable.

## Coverage and audit

| Measure | Count |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with recorded source inspection | 23,930 / 23,930 |
| Research attempts | 49,711 |
| Verified employer or self-employment | 877 / 23,930 (3.6649%) |
| Verified affiliation | 2,453 / 23,930 (10.2507%) |
| Primarily requiring archival review | 9,495 |
| Personnel files marked digitized / actually examined | 11 / 8 |
| Unresolved identities | 10,006 |
| Possible duplicate groups / conflict-flagged profiles | 720 / 845 |
| Commissioned categories / all other categories | 2,409 / 21,521 |
| Positive commissioned flag / all others (including unknown) | 2,556 / 21,374 |
| Citation records / unique documents | 20,571 / 11,504 |
| Claim-source links | 50,596 |

The 147-profile category/flag difference consists of 138 foreign or Allied profiles, eight branch-unknown officers (ten printed filings), and MacGregor's documented rank progression. The eight unknown-branch cases remain in the private review export, without protected identifiers.

The batch added 14 research attempts, five affiliations, nine claims, 49 citation records, and 36 links. Cohort status at close: two documented earlier employers, two temporal reviews, two occupation-only profiles, six archival-review profiles, one conflict and one previously completed profile. Employment and self-employment claims, including unnamed work: 130 confirmed, 1,348 high, 580 medium, 22 low, three unresolved, and 11 conflicting. The [coverage report](research_coverage.md) breaks down all statuses and confidence levels. An inspected source does not necessarily resolve the identity or count as a completed protocol.

## Reproduce or resume

Run `python3 -m scripts.stage_public_snapshot --database "$CHECKPOINT" --directory "$EMPTY_STAGE"` to regenerate the public data. Continue with the third wartime board queue. See [build QA](browser_qa_batch_1607.md) for release checks.
