# Batch 1425: Box 689 documentary review

Visually checked **24** filings: [printed p. 415, rows 26–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=415)
and [p. 416, rows 1–3](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=416).
All are at `230/86/40/03`; none has a printed note. The two
Curtis C. Schultz and the two Audrey B. Schultz/Schulz filings
remain separate. No printed fields or person-to-source memberships
changed.

## Findings

- **Seymour W. (Budd) Schulberg.** His [first-person account](https://archive.dartmouthalumnimagazine.com/article/1982/11/1/to-screenwriting-born)
  describes a paid promotion from reader to junior writer at
  Selznick. [Dartmouth's production history](https://www.library.dartmouth.edu/digital/digital-collections/dartmouth-winter-carnival-posters/the-disenchanted-in-hanover)
  documents his 1939 hiring and rehiring for *Winter Carnival*.
  [AFI](https://catalog.afi.com/Film/8593-WINTER-CARNIVAL) and the
  [Rauner exhibition checklist](https://www.dartmouth.edu/library/rauner/exhibits/handlists/Fitzgeraldlostweekend.pdf#page=1)
  identify Walter Wanger Productions and dated credits and scripts.
  The [Dartmouth authority record](https://archives-manuscripts.dartmouth.edu/agents/people/677)
  and [Los Angeles Times obituary](https://www.latimes.com/archives/la-xpm-2009-aug-06-me-budd-schulberg6-story.html)
  support screenwriting for Samuel Goldwyn around 1941. AFI's
  [June 1942 rights-sale account](https://catalog.afi.com/Film/358-CITY-WITHOUT-MEN)
  does not establish payroll dates or final civilian employment.
  Early Paramount publicity work is qualified from a retrospective
  source; Dartmouth education and student editing are not employment.
  The Wanger and Goldwyn additions are earlier roles on a profile
  already counted in verified-employer coverage.
- **Stuart H. Schulberg.** The [Marine Corps Association](https://www.mca-marines.org/wp-content/uploads/2018/12/Leatherneck-January-2017-sm.pdf#page=60)
  documents journalism study at the University of Chicago before
  Marine enlistment. The [Washington Post obituary](https://www.washingtonpost.com/archive/local/1979/06/30/stuart-schulberg-headed-nbc-news-documentaries/60025e16-9bfd-43a7-a34c-62bfd0eacf18/)
  independently records attendance and earlier Washington Daily News
  employment. The student's university, named newspaper employer, and
  Marine assignment remain separate.
- **Robert E. Schukraft.** The [official Army history](https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/S%20PDF/signal-corps-2.pdf#page=353)
  dates his Fort Hunt detachment to October 1939. This is earlier
  military duty, not civilian employment or a direct OSS transfer.
- **Ignac G. Schultz.** [NARA Entry 220, WN#25798](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-220.html)
  identifies a wartime namesake reporting on Hungarian and Swedish
  affairs. [Dániel Miklós's archival study](https://forumszemle.eu/2024/04/03/aktivizmus-barmilyen-iranyba-vazlat-schultz-ignac-masodik-vilaghaboru-alatti-tevekenysegerol/)
  documents the name-matched journalist's earlier Prague legislative
  service and New York civic work. The connection to the initialized
  personnel jacket remains **probable**. Both earlier civic roles
  are qualified candidate claims; neither is counted as a verified
  affiliation or evidence of a salaried job.
- **Army comparisons.** Eleven full fields returned six agreeing
  cards, one conflicting card and four misses; one shortened-field
  comparison missed. The separate literal comparison returned **73**
  cards across ten names without saturation. The second Curtis C.
  Schultz entry is marked as a conflict; no role was attributed from
  its conflicting card. Four exact cards support broad civilian
  occupational groups, not named workplaces. All six agreeing cards
  are regular Army intake, including two in 1941, not first postings.

## Coverage

Added **24** attempts, **19** affiliations and claims (**12** high,
**7** medium), **46** claim-to-source links and **27** citation
records. Box outcomes: **8** identity review, **4** temporal review,
**6** primary archival review, **2** occupation only, **2** verified
employer, **1** conflicting and **1** completed. Replay retained the
same items. SQLite integrity and foreign-key checks passed.

**23,978** printed rows are linked to **23,930** active profiles;
all profiles have a documented attempt, source inspection and
archival assessment. The database has **44,807** attempts,
**16,655** citations and **9,637** distinct source documents.
**821** profiles have verified named employers (**3.4308%**);
**2,219** have verified affiliations (**9.2729%**). **11,421**
have primary archival-review status. See [status and confidence
counts](research_coverage.md).

## Validation and resume

The staged site has **26,271** HTML routes, **23,930** direct
profiles in **26** shards, and **11** legacy redirects. No prior
routes were lost. All internal links resolved; **55,791** external
URLs were inventoried, not all fetched. All **67** manifest assets
matched (**203,381,948** bytes). No unexpected protected identifiers
were detected in **26,343** artifacts. Manifest SHA-256:
`281d825e081931da6d3b4b8942b6ddab4ff2375960de4e479b05d98426a6c9f5`.

The Python suite ran **1,519** tests with one checkpoint-dependent
skip; that test file passed with the populated database. The
200-profile automated audit passed. The staged release checks passed
on desktop, phone and tablet: **15** Box 689, **33** core, **6**
analysis and **30** axe accessibility checks.

Replay on a private copy of the Batch 1424 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box689-closeout_batch-1425_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 690](../research/box690-opening_2026-12-06.md),
**27** filings. The live site remains the independently verified
[Batch 1424 snapshot](release_batch_1424.md); the staged data
above is not asserted to be deployed.
