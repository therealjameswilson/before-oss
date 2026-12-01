# Batch 1195: page 285 documentary checkpoint (working data)

One first review provides **4 high-confidence claims** for **Just
Lunning**, on [page 285, row 46, box 467](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=285).
**44** profiles on that page await a first attempt; Lincoln Lundquist's
existing outcome remains unchanged.

- [The Herlufsholm alumni directory, entry 1658](https://slaegtsbibliotek.dk/931148.pdf#page=116)
  establishes employment at the **New York State Department of Labor**
  from 1937 and **Georg Jensen, Inc.** from 1939. The latter is his
  last identifiable civilian employer before intervening government
  work, not the immediate predecessor to OSS. Two Harvard degrees
  are schooling, not employment.
- [Frank Hopkins's account](https://tile.loc.gov/storage-services/service/mss/mfdip/2011/2011hop01/2011hop01.pdf#page=76)
  identifies the same name and lieutenant grade, and places his State
  Department work **after** OSS, not before it.
- The directory and a separate government career summary name the
  Foreign Economic Administration in connection with federal work
  beginning in 1942. [NARA's administrative history](https://www.archives.gov/research/guide-fed-records/groups/169.html)
  dates that agency to September 1943. The original office, exact
  employer end dates and titles, and immediate pre-OSS affiliation
  remain unassigned. The government summary was examined through
  an OCR transcription; confirm it against the original before
  adopting more precise chronology. No physical file was reviewed.

Working totals: **23,978** linked original rows; **23,933** active
profiles; **23,644 (98.7925%)** with a recorded attempt; **741 (3.0961%)**
verified named employers; **1,804 (7.5377%)** verified affiliations;
**22,436 (93.7450%)** assessed for archival follow-up; **289** awaiting
a first attempt and **984** in progress. There are **12,150** citations
and **7,393** unique source documents. Claims: **2,112 confirmed**,
**6,890 high**, **4,575 medium**, **535 low**, **513 conflicting**,
and **5 unresolved**. SQLite integrity and foreign keys, and both
documentary regression tests, passed. The currently deployed data stops at the
[page 284 release](release_batch_1194_page284.md).

The private checkpoint is `research/backups/batch1195-page285-documentary.sqlite`.
Replay on a copy of the [page 284 final database](research_batch_1194_page284_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page285-documentary_batch-1195_2026-12-01.json
```
