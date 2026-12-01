# Batch 1195: Army and WTIC checkpoint (working data)

The next [page 285](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=285)
checkpoint records **12** additional first reviews and **9** cited
claims (**3 high**, **6 visibly qualified medium**). Counting the
[Lunning documentary review](research_batch_1195_page285_documentary.md)
and Lincoln Lundquist’s pre-existing review, **14** of the **46**
originals now have reviewed outcomes; **32** await a first attempt.

- [WTIC’s 1931 album](https://www.worldradiohistory.com/Archive-Station-Albums/WTIC-Hartford-1931-6th.pdf#page=15)
  names **Ruel M. Luckingham** among Hartford’s radio technical
  staff. A [1951 broadcasting trade report](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1951/BC-1951-02-12.pdf#page=40)
  independently corroborates his transmitter work. The
  [1939 Connecticut National Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-Connecticut-1939-Part-2-PDF-Book.pdf#page=138)
  documents earlier service as private first class in the **118th
  Observation Squadron, 43rd Division Aviation**. The unit is in
  the right-hand column; it is not the facing medical regiment or
  the artillery unit elsewhere on the page. Neither record establishes
  his exact first OSS day or his last civilian employer.
- All **11** exact-field Army candidates received recorded decisions:
  **7 accepted**, **2 held**, **2 rejected**. The student category
  is not assigned to Ben K. Luck because the Army record contains
  additional, unexplained name text. Chris G. and Christ G. Lulas
  are held as a possible match. The different middle initials for
  Mark L. Lulley and Henry M. Lundh remain conflicts, not aliases.
- Steve H. Lukuchko’s millwright category was recorded before OSS
  existed. The other **6** dated Army categories are qualified because
  the records do not establish the person’s first OSS date. None
  of the seven supplies the name of a school, factory, newsroom,
  employer, or first OSS assignment. No physical files were examined.

| Measure | Working count |
| --- | ---: |
| Linked index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,656 (98.8426%) |
| Verified named employer | 742 (3.1003%) |
| Verified affiliation | 1,806 (7.5461%) |
| Assessed for archival follow-up | 22,448 (93.7952%) |
| Awaiting first attempt | 277 |
| In progress | 984 |
| Archival-review disposition | 11,877 |
| Potential duplicate groups | 717 |
| Profile conflict flags | 727 |
| Citations / distinct evidence documents | 12,159 / 7,398 |

Whole-database claim grades: **2,112 confirmed**, **6,893 high**,
**4,581 medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The live website is still the [verified page 284 release](release_batch_1194_page284.md).

## Resume

Use private `research/backups/batch1195-page285-army-and-wtic.sqlite`,
or replay on a copy of the [Lunning checkpoint](research_batch_1195_page285_documentary.md).
Keep the pinned Army archive and protected comparison private.

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 285 --max-candidates 75
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page285-army_batch-1195_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1195_page285_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page285-luckingham_batch-1195_2026-12-01.json
```
