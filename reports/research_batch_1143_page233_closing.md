# Batch 1143 — page 233 review

All **46** entries on printed page 233 now have an individual
research outcome. **45** received a first review in this batch; the
uninitialed George Johnson had prior preliminary attempts and now has
a case-specific disposition. These are not claims that all 46 original
personnel folders were examined.

- **Larrabee M. Johnson** is documented as a Dartmouth student by
  April 1941. The published class records connect his distinctive full
  name, the “Larry” variant and later OSS service. That school
  affiliation is not an employer, and his later law practice is not
  dated before OSS. See the [opening review](research_batch_1143_page233_opening.md).
- The bounded comparison found **15/21** exact Army field hits and
  **0/5** optional padded hits. Two of the 15 exact candidates were
  accepted on additional identity evidence, two conflicted, and **11**
  were held. Harry F. Johnson's accepted Army identity match dates to
  November 1945 and therefore does not place the associated civilian
  occupation before OSS. George W. Johnson's full name alone occurs
  **168** times in the Army file.
- Two separately indexed **James H. Johnson** records have different
  protected fields. Neither optional prefix experiment found a qualified
  name match. No records were merged.
- The **George Johnson** pilot and **Frederick Bancroft Johnson** wartime
  aviation histories are retained as leads, not merged into the indexed
  George Johnson or Frederick B. Johnson profiles. None has a verified
  field or other documented bridge to those filings.

## SQLite coverage after the batch

| Measure | Count |
| --- | ---: |
| Index rows linked to person entities | 23,978 of 23,978 |
| Active person entities | 23,933 |
| Entities with a saved non-planned research attempt | 21,563 (90.0974%) |
| Entities awaiting a first research attempt | 2,370 |
| Entities with a verified named employer | 669 (2.7953%) |
| Entities with broader verified affiliation evidence | 1,552 (6.4848%) |
| Entities assessed for archival review | 20,299 (84.8159%) |
| Entities in requires-archival-review status | 11,455 |
| Possible duplicate groups / people with conflicts | 716 / 642 |
| Citation entries / unique source documents | 10,575 / 6,242 |

The batch adds **one high-confidence affiliation claim** and **seven**
supporting or contextual links. Totals across all claim types (not
just employers) are **2,099 confirmed**, **6,434 high**, **4,067 medium**,
**531 low**, **509 conflicting** and **5 unresolved**. A stratified
automated consistency audit of **200** profiles passed.

## Resume

The private checkpoint is `batch1143-page233-closing.sqlite`.
To replay from the [opening checkpoint](research_batch_1143_page233_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page233-army_batch-1143_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1143_page233_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page233-closing_batch-1143_2026-11-30.json
```

The first-review queue continues on printed page 234. Separately track
dated predecessor, earlier occupations and original-file review needs.
