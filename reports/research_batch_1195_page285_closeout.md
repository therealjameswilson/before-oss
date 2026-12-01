# Batch 1195: page 285 closeout

All **46** [printed rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=285)
are represented by distinct profiles with reviewed outcomes. The batch
provides **45** first reviews and **13** cited claims (**7 high**,
**6 visibly qualified medium**). It retains the earlier Lincoln
Lundquist outcome. The name columns were checked against the image.

- **Just Lunning:** The [Herlufsholm directory](https://slaegtsbibliotek.dk/931148.pdf#page=116)
  documents his 1937 New York State Department of Labor employment and
  his 1939 start at **Georg Jensen, Inc.**, the last identifiable
  civilian employer before intervening federal work. The first
  assignment in the government is not safely named: the reported
  agency did not exist in 1942. A [first-person memoir](https://tile.loc.gov/storage-services/service/mss/mfdip/2011/2011hop01/2011hop01.pdf#page=76)
  puts his State Department role after OSS. Harvard attendance is
  not counted as employment.
- **Ruel M. Luckingham:** [WTIC’s 1931 album](https://www.worldradiohistory.com/Archive-Station-Albums/WTIC-Hartford-1931-6th.pdf#page=15)
  documents radio technical staff work, independently corroborated
  by the trade press. The [1939 Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-Connecticut-1939-Part-2-PDF-Book.pdf#page=138)
  documents the **118th Observation Squadron** as a separate role.
  Neither source establishes the immediate or last civilian affiliation.
- The **11** exact Army comparisons produced **7 accepted**, **2
  held**, and **2 rejected** decisions. Seven civilian categories
  were recorded, none a named employer. The **Lintard C. Luke**
  comparison requires adding a leading zero to match field lengths
  and remains independently uncorroborated. The printed length is
  preserved and no role is transferred.
- The **John P. Luciani and Michael Luciano** filings share a
  printed field, but no Army card supports a merger. The New York
  Municipal Archives identifies **Charles** Luciano under the
  queried nickname, not the indexed **Michael**. The **Helen Ludwig
  and Helen N. Ludwig** originals likewise remain separate.
- **Hilmer Lundbeck Jr.** has a historical shipping lead, but no
  first wartime posting corroborates the otherwise ungraded filing.
  **Alvin E. Lundquist’s** 1955–56 university appointment and
  **Joseph F. Lukitsch’s** same-name Army interview do not establish
  a relevant job or independently identify the printed record.
  No physical files were reviewed.

Page dispositions: **19** identity reviews, **15** archival
referrals, **7** occupation-only outcomes, **2** conflicts,
**1** documented earlier employer, and **2** verified-employer
outcomes (including the pre-existing Lincoln Lundquist review).

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,688 (98.9763%) |
| Verified named employer | 742 (3.1003%) |
| Verified affiliation | 1,806 (7.5461%) |
| Assessed for archival follow-up | 22,476 (93.9122%) |
| Awaiting first attempt | 245 |
| In progress | 984 |
| Archival-review disposition | 11,892 |
| Potential duplicate groups | 717 |
| Profile conflict flags | 727 |
| Citations / distinct evidence documents | 12,171 / 7,408 |

Whole-database claim grades: **2,112 confirmed**, **6,893 high**,
**4,581 medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity, foreign keys, the 200-profile structural audit,
**810** Python tests and the **67**-asset local manifest check passed.
All **23,933** static profiles matched the public data. **78** browser
checks passed, including **30** accessibility checks. Internal links
resolved across **25,896** HTML files; **54,447** distinct external
URLs were inventoried, not all fetched. No unexpected protected identifier
appeared across **25,968** public artifacts.

## Resume

Use private `research/backups/batch1195-page285-final.sqlite`, or
replay the closeout bundle on a copy of the [Army and WTIC checkpoint](research_batch_1195_page285_army_and_wtic.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page285-closeout_batch-1195_2026-12-01.json
```

See the [verified public release](release_batch_1195_page285.md)
and the [page 286 documentary checkpoint](research_batch_1196_page286_documentary.md).
