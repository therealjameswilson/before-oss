# Batch 1192: page 282 closeout

All **46** [printed rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=282)
remain separate profiles and have a recorded first review. This includes
the [opening 14](research_batch_1192_page282_opening.md), 10 targeted
documentary reviews, and 22 additional case-specific adjudications.
The page has **36 identity referrals**, **5 occupation or non-employer
affiliation outcomes**, and **5 archival referrals**. Six cited claims
were added: **5 high** and **1 visibly qualified medium**. This page
does not add a verified named employer.

- Lester E. Bush's [CIA-hosted history](https://www.cia.gov/static/Fighting-Doctors-of-OSS.pdf#page=10)
  says **William Farnsworth Loomis** was recruited directly from
  the **Camp Hale Mountain Group** in May 1944. A [1937 Harvard
  Crimson article](https://www.thecrimson.com/article/1937/4/26/william-f-loomis-is-no-1/)
  and the history support undergraduate study, not university
  employment. A lead about a hospital internship still needs an
  original appointment or personnel register. No last civilian
  employer is assigned.
- Both **David R. Longenecker** and **David R. Longnecker** are
  retained. The shared protected field and Box 461 are possible
  duplicate evidence, not a merger decision. The **David R. Longacre**
  filing stays separate: Cornell's [alumni record](https://ecommons.cornell.edu/bitstream/1813/27523/1/050_16.pdf#page=24)
  is an identity lead, not a signed OSS linkage.
- The [Texas Jewish Historical Society](https://txjhs.org/wp-content/uploads/2025/10/2025-09-September-TJHS-Magazine.pdf#page=14)
  describes **Thelma Long Brenner** in the OSS. Neither the timing
  of her study nor an earlier employer is established. A [1945
  newspaper](https://www.clinton-county.org/ArchiveCenter/ViewFile/Item/3205)
  reports a **Rosalyn Long** teaching in Michigan but does not
  connect her to the CAF-3 filing.
- **Isabell W. Loofbourrow** is not identified through a relative
  or one of the Frederick filings. A [newspaper obituary](https://www.legacy.com/us/obituaries/inquirer/name/isabel-loofbourow-obituary?id=10925801)
  describes a candidate's own wartime State Department affiliation
  in Bern, but not OSS linkage or sequence. Both Frederick spellings
  remain separate, and the Standard Oil lead stays off the Oil
  Companies page.

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| Recorded research attempt | 23,555 (98.4206%) |
| Verified named employer | 734 (3.0669%) |
| Verified affiliation | 1,793 (7.4917%) |
| Assessed for archival follow-up | 22,349 (93.3815%) |
| Awaiting first attempt | 378 |
| In progress | 984 |
| Archival-review disposition | 11,865 |
| Possible duplicate groups | 717 |
| Citations / distinct evidence documents | 12,088 / 7,344 |

Whole-database claims: **2,112 confirmed**, **6,864 high**, **4,562
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
No physical file was examined. SQLite integrity, foreign keys,
the 200-profile structural audit, **796** Python tests, and local
verification of the **67** public manifest assets passed. The static
build, direct-profile snapshot, **75** browser checks (including
**30** accessibility checks), and internal links across **25,883**
HTML files passed. **54,410** external URLs were inventoried, not
all fetched. The redaction audit found zero unexpected protected
identifiers across **25,955** public artifacts.

## Resume

Use private `research/backups/batch1192-page282-final.sqlite` or
replay on a copy of the [opening checkpoint](research_batch_1192_page282_opening.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page282-documentary_batch-1192_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page282-closeout_batch-1192_2026-12-01.json
```

See the [independently verified public release](release_batch_1192_page282.md)
and the [new page 283 documentary checkpoint](research_batch_1193_page283_documentary.md).
