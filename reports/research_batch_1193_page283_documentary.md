# Batch 1193: page 283 documentary checkpoint (working data)

Three [printed profiles](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=283)
have saved first reviews and **5 high-confidence claims**. Another
**41** on page 283 still await a first review. The reviewed outcomes
are working data only, not yet part of the public site.

- **Frank Lorimer:** the [January 1940 White House conference
  proceedings](https://fraser.stlouisfed.org/title/proceedings-white-house-conference-children-a-democracy-washington-dc-january-18-20-1940-including-general-report-adopted-conference-8539/fulltext)
  list his American University professorship and his distinct
  Population Association of America secretaryship. The [1938
  Librarian of Congress report](https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142284/00142142284.pdf#page=368)
  identifies him directing the National Resources Committee study's
  technical staff. Neither the immediate predecessor nor last
  civilian employer is determined.
- **Gordon Loud:** the [University of Chicago finding aid](https://oi-idb-static.uchicago.edu/multimedia/100319/Finding%20Aid%20-%20Khorsabad%20%282015.07.23%29.pdf#page=3)
  dates his arrival at the Oriental Institute to 1929 and
  documents his work as site director. [Eric H. Cline](https://press.princeton.edu/books/ebook/9780691200446/digging-up-armageddon),
  pp. 291–292 and note 9 on p. 368, connects him to the same Box 463
  filing and reports his May 1942 leave request. This is not a
  signed transfer or precise leave date. The book places the
  Atlantic Refining offer at war's end, not before OSS.
- **Arnold Lorbeer:** a [Wesleyan chapter record](https://www.deltataudeltaarchive.com/wp-content/uploads/2011/11/1932-SPRING_VOL-55_NO-3.pdf#page=62)
  and his [obituary](https://www.legacy.com/us/obituaries/tampabaytimes/name/arnold-lorbeer-obituary?id=7490674)
  support university study. His later Army major grade and OSS
  service corroborate the index; no named civilian employer is
  established.

The working database contains **23,978 linked originals** and
**23,933 active profiles**. Recorded attempts cover **23,558
(98.4331%)**; **736 (3.0753%)** have a verified named employer,
**1,796 (7.5043%)** a verified affiliation, and **22,352
(93.3941%)** an archival follow-up assessment. **375** await a
first attempt and **984** are in progress. It contains **12,097**
citations and **7,353** distinct evidence documents. Whole-database
claims: **2,112 confirmed**, **6,869 high**, **4,562 medium**,
**535 low**, **513 conflicting**, **5 unresolved**. SQLite integrity
and foreign keys passed. No physical dossier was consulted.

Resume from private `research/backups/batch1193-page283-reviewed.sqlite`
or replay from a copy of the [page 282 final checkpoint](research_batch_1192_page282_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page283-documentary_batch-1193_2026-12-01.json
```
