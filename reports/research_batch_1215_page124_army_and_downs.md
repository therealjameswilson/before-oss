# Batch 1215: page 124 Army and documentary review

Reviewed **13** previously uninspected profiles, resolving none by name
alone. The bundle has **5** cited claims (**2** high, **3** qualified), and
the review ledger records **7** candidate decisions. The previously
inspected Myftar S. Dragoti and Spiros D. Drakos conflicts remain separate
and were not counted again.

- **Kenneth T. Downs** is named in a [contemporary CBS coverage
  log](https://www.worldradiohistory.com/Archive-CBS/CBS-Sponsored-Programs-1938-10.pdf#page=44)
  with International News Service in Paris. [Violet Sweet Haven's account
  and dispatch instructions](https://resourcespacec2.svsu.edu/mount/library/archives/public/Follett/documents/65_79/KFP067_24cb.pdf#page=3)
  identify him as the wire service's Paris bureau manager in 1939.
  [TIME's 1943 profile](https://time.com/archive/6766285/battle-of-sicily-a-matter-of-days/)
  describes former newsman Major Kenneth Downs on Terry Allen's Army
  staff; a [1945 report](https://s3.amazonaws.com/cul-hydra/nur/nur02024/pdfs/nur02024.pdf#page=7)
  identifies him at the indexed lieutenant-colonel grade with OSS.
  International News Service is documented earlier employment, not a
  verified immediate predecessor or definitively last civilian job.
- **David W. Doyle** matches a separate Army record that gives David
  William Doyle. The [school's alumni magazine](https://www.greshams.com/wp-content/uploads/2022/01/2014-OG-Magazine-web.pdf#page=109)
  gives 1938–1942 at Gresham's. The
  [Princeton notice](https://www.princeton.edu/~paw/archive_new/PAW01-02/05-1121/books.html)
  corroborates his memoir authorship, but his Princeton education is
  postwar. The earlier school status is qualified; a British-to-U.S.
  transfer chronology still needs signed records.
- **Alfred E. Downs**, **Donald E. Dozois**, and **Frank L. Drago** have
  dated Army categories for authors/editors/reporters, drivers, and motor
  vehicle mechanics respectively. These categories do not name employers.
  Only the first has a record date before OSS's establishment; the other
  two remain temporally qualified.
- The two **Millard P. Downey** rows, and the **Doyle V. Downey** rows
  across pages 123–124, are separate originals with no justified merge.
  **John A. Dowty's** compatible Army lead requires padding and receives no
  earlier role. The [1928 engineering proceedings](https://www.worldradiohistory.com/Archive-IRE/20s/IRE-1928-04.pdf#page=22)
  establish a Carl Dreher career at NBC, but not which Carl Dreher appears
  in the OSS filing.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,894 / 23,933 |
| Profiles with a verified named employer | 756 / 23,933 (3.1588%) |
| Profiles with a verified affiliation or status | 1,850 / 23,933 (7.7299%) |
| Profiles assessed for archival follow-up | 22,954 / 23,933 (95.9094%) |

**1,039** profiles still lack an inspection, including **29** on page
124. Research dispositions: **555** verified employer, **441** earlier
employer, **3,556** occupation/status only, **362** completed, **1,150** no
reliable result after protocol, **11,987** archival review, **3,943**
identity review, **258** temporal review, **656** conflicting, **2**
blocked by source access, **220** candidate found, **803** in progress,
and **0** not started. Claim counts: **2,113** confirmed, **6,966** high,
**4,658** medium, **535** low, **514** conflicting, and **5** unresolved.
There are **717** possible duplicate groups, **739** conflict flags,
**12,473** citations, **7,623** unique documents, and **36,954**
claim-to-source links.

All **854** Python tests passed. The private checkpoint passed integrity
and foreign-key checks and retains all **13** new attempts.

No new physical dossiers were inspected. This is a research checkpoint,
not a public build; **95** source inspections and **30** cited findings are
now ahead of the verified [Batch 1209 release](release_batch_1209.md). No
confirmed oil-company employment was added.

Resume from `research/backups/batch1215-page124-army-and-downs.sqlite` or
apply the following on the Batch 1214 private checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page124-army-and-downs_batch-1215_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1215_page124_army.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 124 --limit 50
```
