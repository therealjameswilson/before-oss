# Batch 1197: page 287 documentary checkpoint (working data)

Two first reviews on [page 287](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=287)
provide **3 high-confidence claims**. **43** profiles on the page still
await a first review. Elizabeth P. MacDonald’s existing result is retained.

- **Alastair MacBain:** the [official 1940 Poughkeepsie Regatta program](https://exhibits.archives.marist.edu/files/original/c6e896a2efa97415f9274119f122bbe2333a904f.pdf#page=12)
  identifies him as assistant to Columbia’s head crew coach, Hubert
  Glendon. The [historical nomination](https://www.rothschilddesign.com/hp/documents/Macbain_Farm_Nomination_report.pdf#page=7)
  and [CIA’s separate identification](https://www.cia.gov/stories/story/hollywood-and-the-office-of-strategic-services/)
  corroborate the career and the OSS link. His Columbia class of 1929
  is recorded as student history, not employment. Neither claim
  identifies his final role before OSS. Separate evidence will be
  needed for Gavin K. MacBain, the next printed row.
- **Achille Maccarone:** the [Washington Post obituary](https://www.washingtonpost.com/archive/local/2002/11/14/obituaries/f841aa4a-5d56-4367-938b-180fd0432cc9/)
  documents coal mine and steel mill work around Washington,
  Pennsylvania, before entry into the Army in 1942. The exact Army
  comparison independently dates the entry. The final mine or mill
  is not known, neither employer is named, and the later tavern
  is not assigned as pre-OSS employment.

Working totals: **23,978** linked original rows; **23,933** active
profiles; **23,735 (99.1727%)** with a recorded attempt; **746 (3.1170%)**
verified named employers; **1,817 (7.5920%)** verified affiliations;
**22,521 (94.1002%)** assessed for archival follow-up; **198** awaiting
a first attempt and **984** in progress. There are **12,217** citations
and **7,439** unique source documents. Claim grades: **2,113 confirmed**,
**6,917 high**, **4,588 medium**, **535 low**, **513 conflicting**, and
**5 unresolved**. SQLite integrity, foreign keys and both targeted
tests passed. The [live release](release_batch_1196_page286.md) does not
yet contain the new research.

Resume from private `research/backups/batch1197-page287-documentary.sqlite`
or replay on a copy of the [page 286 final database](research_batch_1196_page286_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page287-macbain_batch-1197_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page287-maccarone_batch-1197_2026-12-01.json
```

Preserve Maccarone’s earlier industrial chronology when reviewing the
Army candidate. The Army card is corroboration, not evidence of a
named steel or coal company.
