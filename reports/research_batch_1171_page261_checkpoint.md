# Batch 1171: page 261 working checkpoint

An initial manual review is saved for **21 of 46** distinct profiles from
[page 261](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=261).
The batch adds **25** cited claims: **10 high** and **15 medium**.
All 46 had earlier discovery-only Library of Congress attempts with no source
reviewed, so this checkpoint does not increase the number of profiles with
a recorded attempt. The public site still reflects the
[verified page 260 release](release_batch_1170_page260.md).

- **Kenneth Kurihara:** A [September 1943 Daily Iowan notice](https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-09-30.pdf#page=3)
  identifies three earlier years of economics lecturing at the **University
  of the Philippines**. The same notice announces a Yale-based Army teaching
  position. It does not establish who paid him, that he actually took up that
  appointment, or that it immediately preceded the OSS service reported
  in [Pacific Citizen](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.023_%2311_Sep_21_1946.pdf#page=2).
  Documented education at Ohio Wesleyan, Oberlin and Iowa is separate.
- **Andrew Yoshinobu Kuroda:** Herb Gordon's
  [1952 interview](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.034_%2301_Jan_05_1952.pdf#page=2)
  places his work teaching Japanese for the Army at the University of Michigan
  immediately before joining OSS in May 1944. This was not necessarily
  employment by the host university. Kuroda's earlier Wapato and Salem
  pastorates appear in the [1941 Capital Journal](https://oregonnews.uoregon.edu/lccn/sn90066132/1941-07-03/ed-1/seq-2/)
  and the [institutional biography](https://www.uudb.org/kuroda-andrew-yoshinobu/);
  neither establishes a payroll arrangement. His three school affiliations
  remain student records.
- **Takumi F. Kurimoto** and twelve other profiles have dated Army
  occupation categories without a named civilian employer. The remaining
  accepted comparisons give no safely interpretable occupation in this pass.
  Four different literal names returned under protected Army fields, including
  the **Shoishi Kurahashi** filing; their date or occupation was not transferred.

## Counts

**23,978/23,978** original rows linked to **23,933** active person entities;
**22,695 (94.8272%)** with a recorded attempt; **716 (2.9917%)** with
a verified named employer; **1,710 (7.1449%)** with a verified affiliation;
**21,471 (89.7129%)** assessed for archival follow-up; **1,238** not started.
The whole working database has **2,105 confirmed**, **6,730 high**, **4,385
medium**, **535 low**, **513 conflicting**, and **5 unresolved** claims;
**11,546** citations refer to **6,930** distinct source documents.

For page 261: **1** completed, **1** documented earlier employer, **13**
occupation-only, **4** conflicting sources, **2** archival referrals, and **25**
still in progress. Neither of the two printed Mary Kuschke rows has received
manual review in this checkpoint; keep them separate.

## Resume

Use the validated private backup
`research/backups/batch1171-page261-reviewed-documentary-army.sqlite`
in the active workspace. To replay the updates in a separate working copy of the
[page 260 backup](research_batch_1170_page260_closeout.md#resume):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page261-opening_batch-1171_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page261-army_batch-1171_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1171_page261_army.csv
```

Review the other 25 rows and preserve rejected candidates and documentary
gaps. Where a file exists only in the archive, keep the unresolved question
with the printed row, page, location, and box.
