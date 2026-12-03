# Batch 1339: Box 603 documentary review

**December 3, 2026.** Reviewed all **29** Box 603 filings at location
230/86/38/05: [printed p. 367, rows 44–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=367)
and [printed p. 368, rows 1–26](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=368).
The redacted renders confirm the location change and the literal notes
**French**, **Extract fr**, **Polish Ar**, and **Also 348**. No original
personnel jacket was opened.

- **Wallace B. Phillips:** The [American Ambulance history](https://aagb.org.uk/the-organisation/)
  identifies Wallace Batna Phillips as founder of the British Pyrene
  Company in 1914 and lists him as chairman in 1940. It distinguishes
  his volunteer ambulance work from the business. [Khalil’s archival
  study](https://escholarship.org/content/qt0t00c8pw/qt0t00c8pw.pdf#page=91)
  documents his separate Coordinator of Information assignment directing
  the Special Information Service by November 1941. Neither source fixes
  the end of the business role or the effective date of his OSS assignment.
- **Robert S. Phillips:** An [Army order dated July 1, 1944](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT_0060.pdf#page=1)
  confirms his identity by name, grade and protected officer reference.
  It dates wartime OSS duty, not his earlier unit or civilian job.
- **John U. Physioc and Santo Piazza:** A [1936 UNC yearbook](https://upload.wikimedia.org/wikipedia/commons/a/a2/Yackety_yack_%28serial%29_%28IA_yacketyyackseria1936univ%29.pdf#page=141)
  and [Stamford wartime roll](https://stamfordhistory.org/marcus-research-library/stamfords-world-war-ii-service-roll/ww-ii-p/)
  support a qualified education lead for Physioc, not an employer.
  [Piazza’s obituary](https://www.legacy.com/us/obituaries/bakersfield/name/santo-piazza-obituary?id=21037474)
  reports Navy and OSS service but places his shipyard employment after
  discharge. His earlier employment and the index note remain unresolved.
- The Army comparison supported **11** dated entry records and **9**
  documented civilian occupation categories, not nine named employers.
  Paul A. Phillips's June 1941 entry predates COI. Kenneth H. Phillips's
  reserve entry does not establish active duty. The two William R. Phillips
  filings in Boxes 602 and 603 remain separate. The exact spelling
  Perecles is retained, and uncertain occupation codes were not expanded.

Added **25** claims (**3 high**, **22 qualified medium**) and **70**
claim-to-source links. Dispositions: **7** archival reviews, **10** temporal
reviews, **11** identity reviews, and **1** documented earlier employer
outcome. The working inventory has **14,786** citations to **8,739**
distinct documents.

All **23,978** printed rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. This does
not establish full protocol completion. **2,052 (8.5743%)** have verified
affiliations, **799 (3.3386%)** have verified employment or self-employment,
and **12,284** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, protected-field exclusion,
source row and link preservation, and the [200-profile audit](profile_audit.md)
passed. The audit used SQLite's in-memory temporary storage after the
default disk-backed sort ran out of space. Next is Box 604, printed
p. 368 rows 27–46 and p. 369 rows 1–5, location 230/86/38/05.
The [public snapshot](release_batch_1320.md) is unchanged.

All **1,143** Python tests passed in two runs: **1,142** with exclusive
locking limited to temporary test databases, and the one test that
requires two concurrent connections with normal locking. The unmodified
full test run hit local SQLite shared-memory allocation errors; production
settings and the test suite were not changed for this workaround.

## Resuming

Use the private `batch1339-box603-recheck.sqlite` checkpoint for Box 604.
To reproduce it, copy the closed Batch 1338 checkpoint to a new database
and run:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box603-closeout_batch-1339_2026-12-03.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

The bundle records comparisons and source citations, not the protected
numbers or source response bodies. The Army comparison can be reproduced
with the documented official bulk input and the adjacent batch generator.

On the local machine, the final dissertation-title correction was verified in
the database with its SQLite write-ahead log. Do not copy the database
file by itself or read it as immutable until the log has been folded back
into the database. The reviewed bundle also reproduces the correction
directly from the previous closed checkpoint.
