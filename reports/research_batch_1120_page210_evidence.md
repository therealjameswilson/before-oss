# Batch 1120 — page 210 evidence checkpoint

This private checkpoint adds **13** saved first reviews to the
[two opening reviews](research_batch_1120_page210_opening.md),
for **15/46** on printed page 210. It is not a new release.

- **George H. Hobson (210/21).** [A 1944 OSS board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=60)
  verifies civilian work as a section director and sales manager at
  United States Television Manufacturing Corporation. The interview
  and Army record agree on the date of entry into the Army. The firm's
  dates, his last civilian job and the specific unit before OSS are
  not established. The Army's separate radio-operator category is
  not a named employer.
- **Four earlier occupational categories** are documented for
  George Hlodash (shipping and receiving), Bern T. Hoagland
  (waiter/waitress outside private-family work), Frederick A. Hoefer
  (social or welfare work), and Raymond J. Hoelter (stock clerk).
  These are dated Army observations, not named jobs. The 1949
  court-work description in the [parole article](https://scholarlycommons.law.northwestern.edu/jclc/vol40/iss2/3/)
  belongs to Hoefer's coauthor. The Hoelter obituary does not date
  the beginning of the steel employment it describes.
- **Carl L. Hobson and Donald J. Hoeller** have the same numeric
  civilian code, but only Hobson's entry follows the May 1943 student
  instruction. No school is identified for him. No student claim
  is assigned to Hoeller. Neither is merged with other profiles.
- **Joseph M. Hoberg and Thomas J. Hodson:** the first Army
  comparison returned a materially different name and was rejected.
  A one-letter discrepancy in the second remains a possible match,
  without any inherited occupation claim. Across all nine Army
  comparisons, seven were accepted, one rejected and one left probable.
- **Gerard J. Hodkinson (210/38).** The [OSS award list](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf)
  confirms OSS context for the indexed captain; the University of
  Detroit's [1941](https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1940-1941/vn_1941-03-26.pdf)
  and [1942](https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1941-1942/vn_1942-03-25.pdf)
  reports support prior commerce student status, not employment.
- **Jane Alice Hockwalt and the two Hofer filings:** Hockwalt's
  [obituary](https://www.legacy.com/us/obituaries/news-press/name/jane-hockwalt-obituary?id=50641106)
  identifies OSS cartography, but it does not date her brief teaching
  or name the school. The two Hofer filings remain separate; the
  older naval officer's brokerage career is not assigned to either
  file, and the younger namesake is not attributed to the index.

Across the **35** page 210 profiles still unreviewed after the Army
checkpoint, a further discovery scan checked **9,200,232** Army
rows (raw SHA-256 revalidated). It produced exact-name leads for
**13** profiles, none of which is an identity by name alone.
No matching zero-padded numeric field was found for this discovery
cohort; officer and civilian coverage remains limited. Next:
inspect the remaining **31** p. 210 profiles using date, grade,
branch, roster or employment corroboration; use Boxes 338 and 339
for unresolved identities and chronology.

Working counts: **23,978/23,978** linked source rows;
**20,587/23,934 (86.0157%)** people with saved attempts;
**646 (2.6991%)** with verified named employers;
**1,473 (6.1544%)** with verified affiliations;
**19,331 (80.7679%)** assessed for archival follow-up; and
**9,975** claim-linked citations across **5,836** documents.
**3,347** people still await a first review. This measures
first review, not completion of all follow-up research.
See the [coverage report](research_coverage.md) for status and claim counts.

Validation: **563** Python tests passed, including all four page
210 replay tests. The **200-profile** data audit and SQLite
integrity and foreign-key checks passed. A scratch public export
regenerated all **23,934** search records with zero unexpected full
identifier matches across **69** public assets. No new site
build or deployment was made for this partial batch.

The private checkpoint is `batch1120-page210-evidence-validated.sqlite`.
To replay this addition onto the [opening checkpoint](research_batch_1120_page210_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-army-and-hobson_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1120_page210_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-student-and-identity_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
