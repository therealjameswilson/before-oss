# Batch 1170: page 260 working checkpoint

**20** of **46** original index rows on [page 260](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=260)
have a first review, and the checkpoint adds **17** cited claims. The public
site reflects the separately verified page 259 release.

- **Eugene Michel Kulischer:** [Mark Tolts’s archived research](https://www.demoscope.ru/weekly/2017/0733/nauka04.php)
  identifies the **International Labour Office** as the workplace before his
  1943 OSS appointment, corroborated by the wartime project’s [imprint](https://iucat.iu.edu/ius/3191845).
  The University of Berlin teaching post is documented, but the sources
  disagree on the end year. His Kyiv appointment to lecture is recorded
  separately from paid work and from early student status in Saint Petersburg.
- **Kharb Kunjara:** A [December 1941 State Department memorandum](https://history.state.gov/historicaldocuments/frus1941v05/d388)
  places him with the Thai Legation as military attaché. The [National Park
  Service history](https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf#page=24)
  corroborates the role and provides the full name and later liaison context.
  His Thai appointment is not classified as U.S. service or civilian employment.
- **Carl J. Kulsrud:** A [1936 review](https://www.usni.org/magazines/proceedings/1936/september/book-reviews)
  identifies the University of Louisville appointment. It remains qualified
  until a separate contemporary record connects him to the OSS filing.
- **Army comparisons:** **18** Army returns correspond to **17** original
  index rows. Eleven support an occupation or student category without a
  named employer. Two unambiguously conflicting names were rejected; a third
  distinct-name result and one plausible result share the same field for
  George S. Kruly. Neither supplied a verified occupation. Three further
  matches lack an interpretable or date-relevant category for pre-OSS work.

The working database has **23,978** linked index rows and **22,669 / 23,933
(94.7186%)** profiles with documented attempts, **714** verified named
employers, **1,705** verified affiliations, and **21,428** assessed for archival
follow-up. **1,264** still await a first attempt. Claims: **2,105** confirmed,
**6,715** high, **4,367** medium, **535** low, **513** conflicting, and **5**
unresolved. The database has **11,499** citations across **6,896** documents.

## Resume

Use `research/backups/batch1170-page260-reviewed-army.sqlite` in the active
private workspace. To reproduce it from the page 259 closeout backup:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page260-opening_batch-1170_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page260-army_batch-1170_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1170_page260_army.csv
```

The next pass should review the **26** outstanding page 260 lines. Keep both
Virginia J. Kuch rows and the Kubachka/Kubuchka spellings separate unless
independent evidence corroborates identity.
