# Batch 1146 — page 236 closing review

All **46** printed rows on page 236, spanning Boxes **381–383**, now
have individual first reviews on **46** separate profiles. The closing
bundle adds **28** first outcomes, not 28 claims or completed historical
protocols. The whole page has **35** identity holds, **four** requests
for original archival review, **three** chronology holds, **two**
occupation-only findings, and **two** substantive identity conflicts.

- The two numbered **John H. Jones** filings in Box 381 and the
  unnumbered **Robert H. Jones** filing in Box 382 remain distinct.
  Release QA corrected the earlier description of Robert as a third
  John H. Jones; no identities or occupations were merged. An independently
  researched [458th crew roster and casualty record](https://458bg.com/combat-crews/jonesj/)
  names John Jacob Jones Jr.; its protected field does not match the
  different **John J. Jones** index row. The pilot's history was not
  assigned to the indexed person.
- The **Jack C. Jones** rank and short field are preserved. The
  [Navy register](https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1945.pdf#page=425)
  names Jack Jessie Jones; the 1945 Army register's checked Jack J.
  entry and the 303rd roster's Jack C. Timken do not resolve the
  case. **Ralph C. Jones** keeps the literal `also AS` note; its
  meaning and the field's type are not inferred. **Lucelle P.
  Jones** retains the original spelling, distinct from lookup aliases.
- The [opening and documentary reviews](research_batch_1146_page236_documentary.md)
  preserve **Leander P. Jones** (sales clerk), **Ross A. Jones**
  (mechanic or repairer), and **Ruth L. Jones** (qualified auxiliary
  status and a separate civilian stenography or typing category).
  These do not name a civilian employer or establish an immediate
  predecessor. The Army field conflicts for **Loyd E. Jones** and
  **William M. Jones Jr.** remain unassigned.
- **Cleveland H. Storrs** remains a separate follow-up on printed
  page 451. The Yale bulletin transcription reports his oil-company
  presidency in **1923–1927**. It is a qualified earlier-work claim,
  not a verified named employer in default analytics, an immediate
  predecessor, or a final civilian employer. The Oil Companies
  category includes it with a visible medium-confidence label.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Printed index rows linked | 23,978 of 23,978 |
| Active person profiles | 23,933 |
| Profiles with saved non-planned research attempts | 21,699 (90.6656%) |
| Profiles awaiting a first attempt | 2,234 |
| Verified named employer | 671 (2.8037%) |
| Broader verified affiliation evidence | 1,561 (6.5224%) |
| Assessed for archival follow-up | 20,432 (85.3717%) |
| Requires archival review status | 11,466 |
| Possible duplicate groups / people with conflicts | 716 / 647 |
| Citation entries / unique source documents | 10,668 / 6,305 |

The release adds **two high** and **five medium** claims across
page 236 and the Storrs follow-up, with **27** claim-to-source links.
The closing bundle does not add claims. Across all claim types, there
are **2,099 confirmed**, **6,451 high**, **4,076 medium**, **531 low**,
**509 conflicting** and **5 unresolved** claims. These are not employer
counts. The 200-profile automated consistency audit, SQLite integrity
and foreign-key checks, and public-export privacy check passed. The
private exports contain **37,189** research-attempt rows and **23,454**
individual source-row requests on the archival pull list.

## Resume

Continue from the private `batch1146-page236-release.sqlite` or import
the closing bundle and the corrected opening evidence into a copy of
the documentary checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page236-closing_batch-1146_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page236-opening_batch-1146_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1146_page236_opening.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```

Continue the first-review queue on printed page **237**. The
remaining auxiliary candidates and all held identities and temporal
cases retain their separate follow-up queues.
