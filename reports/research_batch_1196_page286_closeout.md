# Batch 1196: page 286 closeout

All **46** [printed rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=286)
are preserved as distinct reviewed profiles. The batch records **45**
first reviews, **3** follow-ups and **29** cited claims (**1 confirmed**,
**21 high**, **7 visibly qualified medium**). The earlier Betty A.
Lussier profile is retained. The printed name columns were checked
from the facsimile.

- **LaRue R. Lutkins** describes an explicit transfer from Army basic
  training at Fort Belvoir into OSS. **Angelo N. Lygizos** worked at
  New York’s Gavallas restaurant before later, unnamed restaurant
  work in Holyoke. See the [opening documentary checkpoint](research_batch_1196_page286_documentary.md).
- **Richard H. Lyford** worked at Disney Studio before his Army
  service. **Peter K. Lutken Jr.** served with British V Force before
  OSS. See the [Army and film checkpoint](research_batch_1196_page286_army_and_film.md)
  for both chronologies, the **21** Army decisions and **9** cited
  civilian categories that do not name employers.
- **Nita Lussier:** a [1945 OSS assignment order](https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=67)
  lists Nita and Bette Lussier separately. [Betty’s memoir](https://www.everand.com/book/362571120/Intrepid-Woman-Betty-Lussier-s-Secret-War-1942-1945)
  records Nita’s 1940 freshman year and household work for room and
  board. The household is unnamed; the University of Maryland is
  not her employer. The reported Canadian service still needs an
  independently dated personnel record.
- **Richard S. Lyman:** [Duke’s archive](https://mcarchives.duke.edu/richard-s-lyman-papers)
  places his Peking professorship in 1932 and the Duke chair in
  1940, before his documented work for OSS. No immediate departure
  from Duke is proved. The uninitialized Richard Lyman filing and
  the conflicting Robert Lyman Army result remain separate.
- **Guiseppe Lupis:** a [1941 consular report quoted in Ammentu](https://www.centrostudisea.it/index.php/ammentu/article/download/9/11#page=11)
  identifies Giuseppe Lupis as Mazzini Society secretary. The
  [OSS inventory](https://www.istitutocampanoresistenza.it/sito/wp-content/uploads/2021/10/Rg-226.pdf#page=11)
  records a January 1943 visit, not an appointment. The identity is
  **probable** and the affiliation is **qualified**, not paid work
  or a default analytic result. The original Guiseppe spelling stands.
- Other namesake checks include an anachronistic Joseph E. Luntz
  obituary and Walter F. Luthy versus the indexed Walter P. Luthy.
  A same-name Navy chief specialist record for Vollie Lykins does
  not give a first assignment date. No physical files were examined.

Page dispositions: **23** identity reviews, **11** occupation or
other non-employer outcomes, **6** archival referrals, **2** conflicts,
**2** documented earlier employer outcomes and **2** verified-employer
outcomes (including Betty Lussier’s existing review).

| Measure | Count |
| --- | ---: |
| Linked index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,733 (99.1643%) |
| Verified named employer | 745 (3.1129%) |
| Verified affiliation | 1,815 (7.5837%) |
| Assessed for archival follow-up | 22,519 (94.0918%) |
| Awaiting first attempt | 200 |
| In progress | 984 |
| Archival-review disposition | 11,898 |
| Potential duplicate groups | 717 |
| Profile conflict flags | 729 |
| Citations / distinct evidence documents | 12,209 / 7,435 |

Whole-database claim grades: **2,113 confirmed**, **6,914 high**,
**4,588 medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity, foreign keys, the 200-profile structural audit,
**816** Python tests and the **67**-asset local manifest check passed.
All **23,933** static profiles matched the public data. **78** browser
checks passed, including **30** accessibility checks. Internal links
resolved across **25,903** HTML files; **54,470** distinct external
URLs were inventoried, not all fetched. No unexpected protected
identifier appeared across **25,975** public artifacts.

## Resume

Use private `research/backups/batch1196-page286-final.sqlite`, or
replay on a copy of the [Army and film checkpoint](research_batch_1196_page286_army_and_film.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-institutional_batch-1196_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-closeout_batch-1196_2026-12-01.json
```

See the [verified public release](release_batch_1196_page286.md)
and the [page 287 documentary checkpoint](research_batch_1197_page287_documentary.md).
