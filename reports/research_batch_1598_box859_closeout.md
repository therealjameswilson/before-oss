# Batch 1598: Box 859 reviewed

Checkpointed December 13, 2026 (America/New_York). Twenty-eight filings, PDF page 518 rows 3–30, RG 226, Entry A1-224, Box 859, location 230/86/43/06. The official 522-page input was rehashed to the frozen manifest and the left-hand names/rank columns were visually compared against the rendered page. All 28 original rows and all person/source links are unchanged.

- **1 verified employer outcome:** T. Cuyler Young taught at Victoria College within Toronto's university federation. The more specific college replaces the broad University of Toronto entry for that same job, without adding a second employer. The [Pratt Institute report, p. 147](https://files.eric.ed.gov/fulltext/ED041269.pdf#page=155) names the college; [Clinton's memorial](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/4EA1FB9402AB5F3784F362721D11DA94/S0026318400004971a.pdf/in-memoriam.pdf#page=1) and the [Society for Iranian Studies notice](https://associationforiranianstudies.org/sites/default/files/newsletters/Fall1976.pdf#page=7) support the teaching-to-OSS transition. First appointment and separation dates are still unavailable. The later embassy role and similarly named son's career are not pre-OSS evidence.
- **2 earlier affiliations for the same person:** Presbyterian mission work at Rasht and graduate study at the Oriental Institute of the University of Chicago. The mission end year differs across the memorial and [Schayegh's account](https://www.shafr.org/assets/docs/Passport/2019/September-2019/passport-09-2019_0.pdf#page=56); leave the end date blank and retain both estimates. Neither role is counted as employment.
- **6 occupation-only outcomes:** Existing Army category claims retain the dated administrative observation but no longer show the intake date as an end date for accounting, student status, farm work, clerical work, mechanics or typing. A school or named employer is not inferred.
- **1 conflict, 18 needing identity review, 2 primarily requiring archival examination.** Billy B Young's protected field links to a later Army card with a nonagreeing name, not a supported biography. Carleton Young remains separate from the two actor namesakes. Padded comparisons for John C Young and Raymond B Young Jr. failed; two literal comparisons reached the defined review bound. Seven existing individual Catalog locators were distinguished from the bulk Army series. No personnel jacket was examined.

## Audit and coverage

The same bundle was imported twice on one copy and once on an independent replay. The baseline, replay and consistent SQLite export verified 10 stable tables, all original source records and person/source links, and no out-of-cohort changes. The 200-profile structural audit passed seven checks; it is not independent documentary confirmation of 200 biographies.

| Measure | Count |
| --- | ---: |
| Source rows linked | 23,978 / 23,978 |
| Active profiles with a logged research attempt and documented source inspection | 23,930 / 23,930 |
| Retained research-attempt records (all outcomes) | 49,521 |
| Active profiles with a confirmed/high published employer | 869 / 23,930 (3.6314%) |
| Active profiles with a confirmed/high published affiliation | 2,424 / 23,930 (10.1295%) |
| Active profiles primarily requiring archival review | 9,564 |
| Digitized jackets identified / jackets actually reviewed | 11 / 8 |
| Active profiles with unresolved identity | 10,020 |
| Active profiles classified as commissioned / all others (including unknown) | 2,407 / 21,523 |
| Possible duplicate groups / conflict-flagged active profiles | 720 / 843 |
| Citation rows / unique source documents | 20,289 / 11,328 |

Employment and self-employment **claim** counts (not unique people or default analytics): 125 confirmed, 1,339 high, 579 medium, 22 low, 3 unresolved, 9 conflicting. Batch research statuses above reconcile to 28; full-index dispositions and all claim confidence counts are in [the coverage report](research_coverage.md). The change from archival-only to explicit identity review is a triage refinement, not a claim that the remaining archive work has been resolved. The private pull list still has 23,383 rows.

## Resume

Run `python3 -m scripts.prepare_box_review --database "$CHECKPOINT" --army-archive "$ARMY_ZIP" --box 860` from the checkout to regenerate the next worksheet from verified inputs. Boxes 860–865 contain 165 distinct filings after this box in the sequential recheck. This is separate from the wider identity, chronology and archival backlog.

This checkpoint is local and does not change the live GitHub Pages release. See the [browser and export verification](browser_qa_batch_1598.md).
