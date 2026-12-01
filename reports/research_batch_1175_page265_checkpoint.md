# Batch 1175: page 265 working checkpoint

**18** first reviews and **11** cited claims (**4 high**, **7 medium**)
are saved for [page 265](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=265).
Two other entries already had outcomes; **26** still need a first review.
The live site remains on the [verified page 264 release](release_batch_1174_page264.md).

- **Walter C. Langsam** taught at Columbia and then **Union College**.
  [The Bardian (1940)](https://www.bard.edu/library/archive/newspapers/students/Bardian/1940/BA40_10_18.pdf#page=2)
  and a [1939 journal byline](https://academic.oup.com/ahr/article-abstract/44/4/852/68678)
  document Union; a [former student’s published recollection](https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1971_08.pdf#page=56)
  independently corroborates his earlier Columbia teaching and later OSS
  service. His Columbia doctorate is separate from his teaching. Union
  employment may have overlapped OSS, so no immediate transfer or last
  civilian employer is asserted.
- **Mogens Langballe** has a documented Danish physician namesake and
  resistance history; no earlier employer or independent OSS identity
  is established. Two French archive finding aids for **Ernest Lannebere**
  agree on the expanded name, birthplace, and birthday but differ by ten
  years. Both references remain in the file; neither year is adopted.
- The **15** exact Army field returns comprise **8** occupation or
  student observations, **5** different-name rejections, **1** spacing
  lead, and **1** additional cross-page shared-field rejection. **Clinton
  Langhead** and **Clinton B. Laughead Jr.** remain separate filings.
  The Army record supports the Laughead spelling, not assigning the
  earlier work to Langhead. The Laughead file has not yet been reviewed.
- The literal name census intentionally excludes the multiword given
  name **Jettie Mae** during this bounded comparison. It is not a zero-hit
  result. The review now validates the population against the same
  eligibility rule as the census; a regression test verifies both the
  intentional exclusion and failure on genuinely missing census data.

Working counts: **23,978/23,978** original rows preserved; **23,933**
active profiles; **22,848 (95.4665%)** with a recorded attempt; **720
(3.0084%)** with a verified named employer; **1,734 (7.2452%)** with a
verified affiliation; **21,633 (90.3898%)** assessed for archival
follow-up; and **1,085** still without a first attempt. Claims:
**2,105 confirmed**, **6,768 high**, **4,420 medium**, **535 low**,
**513 conflicting**, **5 unresolved**. **11,677** citations point to
**7,040** distinct sources.

## Resume

Use the SQLite-validated private backup
`research/backups/batch1175-page265-army-reviewed.sqlite` in the active
workspace. From a copy of the page 264 release database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page265-opening_batch-1175_2026-11-30.json
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 265
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page265-army_batch-1175_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1175_page265_army.csv
```
