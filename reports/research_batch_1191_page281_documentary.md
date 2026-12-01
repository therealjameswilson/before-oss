# Batch 1191: first page 281 documentary checkpoint (working data)

The [index page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=281)
has **46** distinct profiles. Printed names were checked against the
rendered source. Two previously saved but unadjudicated discovery
attempts now have **2 documented follow-up reviews** and **4 high-
confidence claims**. Neither of these profiles counts as a new first
attempt, and the remainder of the page is not yet fully reviewed.

- **William Wirt Lockwood:** [Princeton's finding-aid index](https://www.princeton.edu/~ferguson/Old_files/colls1.htm.back)
  dates his research-secretary role with the American Council of the
  Institute of Pacific Relations to **1935–40** and the executive-
  secretary role to **1941–43**. The [University of Hawaiʻi correspondence
  register](https://manoa.hawaii.edu/library/wp-content/uploads/2022/02/IPR_SectE_Final.pdf#page=74)
  corroborates his Council work. The [memorial](https://www.phikappapsiarchive.com/wp-content/uploads/2012/03/1979-80_vol100_no1-3.pdf#page=29)
  matches the major rank and dates Army OSS service from 1943. The
  year-level dates do not prove the effective transition or absence
  of overlap. The national council and its international parent are
  distinct organizations linked by the reviewed parent identifier.
- **Robert B. Loftfield:** his [1984 oral history](https://econtent.unm.edu/digital/api/collection/nmhhc/id/18/download#page=5)
  describes early Harvard study and work during summers at an unnamed
  factory. The [University of New Mexico biography](https://hsc.unm.edu/medicine/alumni-giving/memorials/remembrances/memorialprofiles/loftfield.html)
  separately confirms his Harvard education. The recorded interviews
  with chemical companies were not jobs. Study was not university
  employment, and OSS-associated research before the 1944 Army draft
  prevents using the draft date as his first OSS date.

The working database has **23,509/23,933 (98.2284%)** profiles with a
recorded attempt, **734 (3.0669%)** verified named employers, **1,787
(7.4667%)** verified affiliations, and **22,267 (93.0389%)** assessed
for archival follow-up. **424** await a first recorded attempt.
The two outcomes reduce the project-wide `in_progress` count to
**1,024**. Page 281 has **40** profiles still in progress and **4**
unadjudicated candidate outcomes. The working database contains
**12,046** citations across **7,312** unique evidence documents.
Claims: **2,112 confirmed**, **6,857 high**, **4,550 medium**, **535
low**, **513 conflicting**, **5 unresolved**.

SQLite integrity, foreign keys, **791 Python tests**, and Astro and
TypeScript checking passed. Reviewed organization inputs now accept
parent and successor identifiers, keep existing links on older
bundle replay, and reject dangling or self-links. The organization
template links relationships where both profiles are public. The
[verified public site](release_batch_1190_page280.md) is still at
the page 280 closeout.

## Resume

Use private `research/backups/batch1191-page281-documentary-working.sqlite`,
or replay the review on a copy of the
[page 280 checkpoint](research_batch_1190_page280_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page281-documentary_batch-1191_2026-12-01.json
```

Continue the remaining page 281 source adjudication. Do not mistake
the prior library discovery traces for terminal outcomes.
