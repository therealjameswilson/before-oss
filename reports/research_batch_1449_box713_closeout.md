# Batch 1449: Box 713 documentary review

Reviewed all **32** filings at `230/86/40/06`: [p. 428 rows
38–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=428)
and [p. 429 rows 1–23](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=429).
Both directions of set comparison found zero printed or normalized
data and row-to-profile membership changes. Fourteen existing
resolution annotations were updated.

## Documentary decisions

- **Hans Simons:** The [March 1930 Darmstädter Tagblatt](https://exist.ulb.tu-darmstadt.de/3/v/pa000236-0084)
  reports his incoming Stettin post. The visually inspected
  [July 1931 Schlesische Volkszeitung, p. 3](https://sbc.org.pl/Content/466296/PDF/iv4427-1931-313-0001.pdf#page=3)
  explicitly names H. Simons as acting Stettin regional
  president before his Liegnitz appointment. These are separate
  Prussian state postings, not exact effective dates.
  [Philipp Heß's biography](https://api.pageplace.de/preview/DT0400.9783835340848_A33579148/preview-9783835340848_A33579148.pdf#page=26)
  cites 1919 documents for his German League for the League of
  Nations role and [register and dissertation evidence](https://api.pageplace.de/preview/DT0400.9783835340848_A33579148/preview-9783835340848_A33579148.pdf#page=36)
  for his Königsberg studies. Neither is labeled employment.
  The [Bundesarchiv study](https://www.bundesarchiv.de/assets/bundesarchiv/de/Publikationen/BArch/Publikation_Sonderreihe_Prediger-Demokratie.pdf#page=39)
  dates the Berlin director-of-studies role to 1924; the
  [New School history](https://histories.newschool.edu/people/hans-simons)
  describes directing and teaching in 1925–30, while
  [Benno Nietzel's review](https://www.hsozkult.de/publicationreview/id/reb-25459)
  gives 1922 for directorship. Keep the timing disagreement
  visible. The 1935 New School faculty appointment remains
  verified employment. Separate the 1943 deanship: neither
  source dates his first OSS assignment or proves a direct
  transfer, so neither role is asserted as the immediate
  predecessor or verified last civilian job.
- **Simon name clusters:** The two Alfred Simon filings have
  distinct protected matches and different civilian fields:
  mechanics and repair versus student. The [Joseph Simon
  commendation](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=80)
  cannot distinguish the two unnumbered `M/SGT` rows. One
  numbered Joseph T Simon differs by a digit. The exact
  Army result for a different, unranked Joseph Simon is
  kept separate. The broad mining grouping names no employer
  or petroleum work. None of the five Joseph filings was merged.
- **Pierre Simon and Daniel J Simonelli:** Pierre's exact
  protected field hits a Reserve Corps card with an incomplete
  name; do not publish a date or retail occupation from it.
  His [company history](https://www.multiparts.com/about-us/)
  provides qualified Army context, not the identity of a prior
  employer. The firm was founded in 1948. Simonelli's exact
  January 1946 event corroborates identity only, after the
  [October 1945 transfer of OSS functions](https://history.state.gov/historicaldocuments/frus1945-50Intel/d15).
- **Army comparisons:** **16** exact fields gave **12** name
  agreements, **1** damaged-name discrepancy and **3** misses.
  All **3** padded comparisons missed. There were literal
  results for **23** filings; they did not establish matches
  by themselves. Eleven usable dated Army events include
  **3** reserve entries. Nine interpretable civilian categories
  do not supply named employers, and none of the printed
  grades was inferred from a card. The exact August 1940
  Swils Simon event predates COI and formal OSS; no civilian
  role is inferred from its unresolved field.

## Coverage and reproducibility

Added **32** attempts, **26** affiliations, **27** claims
(**15** high, **11** medium, **1** conflicting), **33** citations
and **9** distinct documents. Revised two earlier
affiliations and nine claims, including one change from
high to qualified medium. Reimport did not increase counts.
SQLite integrity, foreign keys and the automated 200-profile
audit passed.

Box 713 dispositions: **13** temporal reviews, **12** identity
reviews, **3** primary archival reviews, **3** existing
identity conflicts and **1** verified-employer result.
Cumulative: **45,423** attempts, **17,230** citations,
**9,870** documents and **11,039** primary archival reviews.
All **23,978** printed rows are linked. All **23,930** active
profiles have a logged attempt, first source check and
archival assessment. **824** (**3.4434%**) have a verified
named employer and **2,252** (**9.4108%**) a verified
affiliation. Assessments are not completed research
protocols. See [coverage](research_coverage.md).

## Public projection

The staged Pages-base build has **26,314** HTML files:
**26,313** directory routes plus 404. Three organization pages
were added and no routes were lost. All **23,930** profile
routes agree with the **26** public shards; all **11** legacy
redirects and internal links resolve. **55,973** external links
were inventoried, not all fetched. Static type checking,
all **1,618** Python tests and all **117** selected browser
checks passed, including **30** axe checks on phone, tablet
and desktop.

All **67** manifest assets match (**207,806,234** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,386** artifacts. Manifest SHA-256:
`ef6ad1c32d1069c69853b8c265d2da02470ec3924e68090cacadd5520983a130`.
This batch is staged, not deployed. The [Batch 1445
release](release_batch_1445.md) remains public.

Replay on a private copy of the audited Batch 1448 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box713-closeout_batch-1449_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 714](../research/box714-opening_2026-12-06.md), **27** filings.
