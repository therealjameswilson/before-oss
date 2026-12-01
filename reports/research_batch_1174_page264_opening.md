# Batch 1174: page 264 opening checkpoint

Three first reviews and three high-confidence cited claims are saved for
[page 264](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=264).
The live site remains on the [page 263 release](release_batch_1173_page263.md).

- **Hans H. Landsberg** was an economic researcher at the **National
  Bureau of Economic Research**, as documented by [Resources for the
  Future](https://www.resources.org/archives/catching-up-with-hans-landsberg/)
  and the [Bureau’s research record](https://www.nber.org/system/files/chapters/c5424/c5424.pdf#page=25).
  His London School of Economics and Columbia University degrees are
  listed separately as education. The endpoint of his civilian work and
  effective OSS transfer date are not established.
- **Hans H. Landesberg**, the differently spelled and unnumbered row, is
  preserved separately. No job, rank or education was copied across from
  Landsberg. A documented physician of the same name is also unassigned.
- **Friedrich Lammerhird:** The
  [OSS awards proceedings](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=119)
  and [Entry 216](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-216.html)
  substantiate his wartime identity under variant spellings. They do not
  identify an earlier employer, and a 1942 namesake is held for comparison
  with the personnel file rather than assigned.

The working database preserves **23,978/23,978** index rows and **23,933**
active profiles. **22,789 (95.2200%)** have an attempt; **719 (3.0042%)**
have a verified named employer, **1,730 (7.2285%)** a verified affiliation,
and **21,577 (90.1559%)** an archival follow-up assessment.
**1,144** still have no attempt, including **41** on page 264. Claims:
**2,105 confirmed**, **6,762 high**, **4,404 medium**, **535 low**,
**513 conflicting**, **5 unresolved**. The database has **11,642** citations
and **7,012** distinct documents.

## Resume

Use the SQLite-validated private backup
`research/backups/batch1174-page264-opening.sqlite` in the active workspace.
To replay from a copy of the page 263 closeout:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page264-opening_batch-1174_2026-11-30.json
```
