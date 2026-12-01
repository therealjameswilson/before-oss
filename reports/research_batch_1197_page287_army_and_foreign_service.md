# Batch 1197: page 287 Army and Foreign Service checkpoint

On [page 287 of the personnel index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=287),
this checkpoint adds **18 first reviews**, **1 corroborating follow-up**,
and **5 cited claims** after the [documentary checkpoint](research_batch_1197_page287_documentary.md).
The full page-287 work to date is **20 first reviews** and **8 cited claims**.
**25 of 46** originals on this page still await first review.

- **Donald R. MacAfee:** [Woodruff Wallner’s contemporary account](https://afsa.org/sites/default/files/fsj-1944-06-june_0.pdf#page=13)
  names him as a clerk at the American Consulate General in Marseilles.
  The [November 1944 Army award](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=72)
  documents his Strategic Services duty and helps identify him; the
  [Foreign Service military roster](https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf#page=40)
  independently connects the initialized name to Army service. The
  consular job is earlier, but neither a direct transfer nor the last
  civilian job is proved.
- **Stanley H. Lyson:** the [National Park Service history](https://www.nps.gov/parkhistory/online_books/oss/chap5.pdf#page=9)
  identifies an archival report written in his OSS capacity. This helps
  locate the correct person, not his pre-OSS employer. **Gavin K.
  MacBain:** [Columbia crew records](https://exhibits.archives.marist.edu/files/original/50fa4b2d031d2b28f19e204494c2a36a11dd6bdf.pdf#page=27)
  and [1944 club minutes](https://images.akc.org/pdf/about/depts/archive/1944.pdf#page=84)
  identify an exact-name lead. Neither establishes his OSS link; his
  brother Alastair’s service is not evidence for Gavin.
- **Army comparison:** all **16** exact-field candidates received
  review decisions: **5 accepted**, **11 held**, **0 rejected**.
  A separate padded-only lead remains outside the exact comparison.
  Junior M. Lyons, William W. Lytzen, William J. Mabie and Chester C.
  Maccarone have **qualified, medium-confidence** occupational categories,
  not employers or verified dates of work. Achille Maccarone’s industrial
  chronology is retained. No held candidate received an Army occupation,
  including the omitted suffix and post-OSS 1946 cases.

| Coverage | Working checkpoint |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,753 / 23,933 (99.2479%) |
| Verified named employer | 747 / 23,933 (3.1212%) |
| Verified affiliation | 1,818 / 23,933 (7.5962%) |
| Assessed for archival follow-up | 22,539 / 23,933 (94.1754%) |

Working queue: **180** not started; **984** in progress; **282** candidate
found; **3,682** need identity review; **255** need temporal review;
**551** verified employer found; **436** documented earlier employer;
**3,498** occupation only; **646** conflicting sources; **1,156** no
reliable result after protocol; **2** blocked by source access;
**11,899** require archival review; **362** marked completed. The last
category is a database status, not a count of all profiles with results.
There are **717** possible duplicate groups, **729** conflict records,
**12,230** citations and **7,448** unique source documents. Claim grades:
**2,113 confirmed**, **6,918 high**, **4,592 medium**, **535 low**,
**513 conflicting**, **5 unresolved**.

Resume from private
`research/backups/batch1197-page287-foreign-service.sqlite`. To replay
on a copy of the documentary checkpoint with the reviewed Army leads
already loaded:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page287-army_batch-1197_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1197_page287_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page287-foreign-service_batch-1197_2026-12-01.json
```

SQLite quick check, foreign keys, four targeted tests, and the private
identifier check passed. The full suite passed **820 tests** on rerun
with a dedicated temporary directory after three transient SQLite
setup errors on the first run. New work is not yet in the
[verified public release](release_batch_1196_page286.md).
Next: review the 25 outstanding rows on page 287 and preserve
case-specific evidence or archival questions before publishing.
