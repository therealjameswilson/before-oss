# Batch 1342: Box 606 documentary review

**December 5, 2026.** Reviewed all **37** filings at location 230/86/38/05:
[printed p. 369, rows 36–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=369)
and [p. 370, rows 1–26](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=370).
Redacted page crops verified the printed names, grades, box boundaries,
and the literal cross-reference **Also 381**. No original Box 606
personnel jacket was opened.

- **John Allen Pilley:** Joseph K. S. Yick’s archival study documents
  teaching at [Anglo-Chinese College in Yangkow](https://archives.gcah.org/bitstreams/facc5ef3-57fc-4053-825e-a8f618e5eed3/download#page=2)
  and an August 1944 Methodist Board of Missions assignment to
  [Mt. Herman School in Darjeeling](https://archives.gcah.org/bitstreams/facc5ef3-57fc-4053-825e-a8f618e5eed3/download#page=3),
  the month before Pilley volunteered for OSS service. The
  [missionary-file inventory](https://assets.cengage.com/gale/psm/9500057C.pdf#page=22)
  separately indexes Pilley’s earlier missionary correspondence. The
  Darjeeling posting is a strongly date-bounded immediate affiliation.
  Neither the school nor the Board is asserted to be his legal or payroll
  employer.
- **Edward F. Pilley:** A [1941 newspaper](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/783b0f64-6169-43dd-9825-1dfb3a7d58a2/content#page=20)
  describes a same-name Texas resident engineer working for consulting
  engineer Joe E. Ward. Neither this source, the follow-up newspaper
  lead, nor the [Texas Tech reference-file inventory](https://www.depts.ttu.edu/swco/reference/reference-list/ref-p.php)
  connects that engineer to either of the two identical index entries.
  The entries remain separate, and neither receives a named employer.
- **Paul Pillois and Wladyslaw Piotrowski:** Wartime OSS awards records
  identify Pillois as a [French gendarme](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=127)
  and place him among [previously active Resistance participants](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=167).
  The same collection names Piotrowski as a [Polish Army sergeant](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=6).
  The records do not establish either man’s prior unit or the date or
  nature of an immediate transfer.
- **David Pinkney:** The [American Historical Association obituary](https://www.historians.org/perspectives-article/david-h-pinkney-1914-93/)
  supplies earlier Oberlin study for the OSS historian candidate. The
  index omits his middle initial, so this is qualified evidence, not
  a verified employer or an immediate affiliation. **Paul P. Hipp**
  and **Paul P. Pipp** remain separate filings despite a shared protected
  reference. The Army comparison found **13** identity-consistent entry
  records and interpreted **12** civilian categories, including two
  student entries. No category names an employer.

Added **32** cited claims (**4 high**, **28 qualified medium**),
**90** claim-to-source links and **37** person-level research outcomes.
Batch dispositions: **3** completed, **1** conflicting, **7** requiring
identity review, **15** requiring temporal review, **2** occupation-only
findings, and **9** requiring archival review. Two of the completed and
both occupation-only outcomes retain an existing status. The working
inventory has **14,869** citations to **8,772** distinct documents.

All **23,978** source rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. These
are not all completed research protocols. **800 (3.3428%)** have
verified employment or self-employment; **2,057 (8.5952%)** have a
verified affiliation; **12,250** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, projected-claim boundaries,
frozen source rows and links, and the [200-profile audit](profile_audit.md)
passed. The Python suite ran **1,157** tests: **1,156** passed in the
checkout, and the one source-database test passed separately against the
private checkpoint. All **11** files in the research update passed a
scan for protected references from Box 606 and the compared Box 336 filing.
The [public snapshot](release_batch_1341.md) remains unchanged.

Resume from the private `batch1342-box606-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 605 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box606-closeout_batch-1342_2026-12-05.json
```

Next: **Box 607**, p. 370 rows 27–44, at the same location.
