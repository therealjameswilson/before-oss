# Batch 1210 opening: Dorfman and Dorrance

This working checkpoint adds **2** source inspections and **3** high-confidence
cited findings. It is not part of the verified Batch 1209 live release.

- The [1940 NLRB annual report](https://www.nlrb.gov/sites/default/files/attachments/pages/node-131/nlrb1940.pdf#page=17)
  records **Isaiah S. Dorfman** as the Chicago region’s attorney and acting
  director. [Doria Marie Lynch’s study](https://scholarworks.indianapolis.iu.edu/server/api/core/bitstreams/aa20f6b1-f74e-4739-a96e-6b19e1c81578/content#page=50)
  independently connects the distinctive name Isaiah Sol Dorfman to the OSS
  Labor Branch and cites its war diary. The 1940 entry dates an earlier
  employer; it does not establish his last job or first OSS assignment.
- The [Lower Merion Historical Society](https://collections.lowermerionhistory.org/home/full-text/contents/gladwyne/)
  puts **John T. Dorrance Jr.** at Princeton, graduating in 1941 before
  Army service. The [Philadelphia Inquirer’s chronology](https://www.inquirer.com/philly/business/a-dynasty-divided-the-dorrance-legacy-of-control-20180807.html)
  places him in the Army Signal Corps at Camp Crowder before later OSS
  service, without proving a direct transfer. Princeton is a student
  affiliation; his later Campbell Soup career is not a pre-OSS job.
  The original index spelling without the suffix is preserved.

The working database links all **23,978** printed rows to **23,933** active
profiles, all with at least one attempt. **22,801** have a recorded source
inspection; **753** have a verified named employer; **1,844** have a verified
affiliation or status; **22,861** have been assessed for archival follow-up.
**1,132** lack a recorded source inspection (**40** on page 122).

Active claim counts: **2,113** confirmed, **6,956** high, **4,641** medium,
**535** low, **514** conflicting, **5** unresolved. Relative to Batch 1209,
the working dispositions add one earlier-employer result (**441**) and one
affiliation or occupation result (**3,541**); in progress falls to **872**.
There are **12,430** source citations, **7,592** unique source documents and
**36,848** claim-to-source links. SQLite integrity and foreign keys passed.

Resume with private `research/backups/batch1210-page122-opening.sqlite`,
or replay on a copy of the page 121 closeout:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page122-opening_batch-1210_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 122 --limit 50
```
