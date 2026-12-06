# Batch 1424: Box 688 documentary review

Visually checked **19** filings on
[p. 415, rows 7–25](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=415).
All are at `230/86/40/03`; the NOTES cells are empty. The printed
`1ST ST` and `P -5` grades are preserved. No printed fields or
person-to-source membership changed.

- **Robert H. Schubel.** The [May 22, 1941 Cranford newspaper](https://www.digifind-it.com/cranford/data/newspapers/citizen-and-chronicle/1941/1941-05-22.pdf#page=4)
  identifies him as a safety engineer at **Liberty Insurance Company,
  New York**. The official Army card agrees with the initialized name,
  nonshared index field, and Union County, New Jersey locality. This
  is a dated earlier job, not a verified last civilian employer.
  The Army intake is June 21, 1944; no first posting is established.
  The checked code list does not define the card's civilian code, so
  it was not used as occupation evidence. The Smithsonian's Warshaw
  collection catalogs the insurer under the same name and locality;
  it does not establish a relationship to Liberty Mutual.
- **George A. Schriever.** The [CIA History Staff account](https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0002.pdf#page=23)
  places his Army service in the Aleutians before Officer Candidate
  School and OSS. The existing school-to-OSS sequence and University
  of Missouri education are retained; no 1933–42 employer is inferred.
- **Elliott W. Schryver.** Chicago's institutional profile dates his
  degree and mentions wartime economist work, not the start of his
  publishing jobs. Pittsburgh places the Putnam editorship in the
  1950s. Columbia and Indiana correspondence indexes do not supply a
  dated pre-OSS publishing appointment.
- **Army and identity checks.** Of five full protected-field
  comparisons, four matched cards and one missed; one shorter-field
  comparison missed. The bounded literal sweep supplied **9**
  candidates for six names. The matched September 1942 reserve cards
  support qualified clerk categories for Arthur J. Schubert and John
  G. Schuetz, not active duty or named employers. Kenneth D. Schuckers
  and Kenneth D. Shuckers remain separate despite the shared field.

Added **19** documented attempts, **7** affiliations, **7** claims,
**15** claim-to-source links and **13** citation records. Dispositions:
**11** archival, **4** identity, **2** temporal, **1** documented
earlier employer and **1** completed. Replay kept the same item counts.
SQLite integrity and foreign-key checks passed.

**23,978** source rows remain linked to **23,930** profiles. All
active profiles have an attempt, source inspection and archival
assessment. The checkpoint records **44,783** attempts, **16,628**
citations and **9,624** unique source documents. **821** profiles
have a verified named employer (**3.4308%**); **2,217** have a
verified affiliation (**9.2645%**). **11,436** have primary
archival-review status. See the [full breakdown](research_coverage.md).

Replay on a private copy of Batch 1423:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box688-closeout_batch-1424_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 689](../research/box689-opening_2026-12-06.md), **24**
filings on pp. 415–416. See the [public release audit](release_batch_1424.md).
