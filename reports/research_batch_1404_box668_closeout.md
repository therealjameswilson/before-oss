# Batch 1404: Box 668 documentary review

Reviewed all **23** filings at `230/86/39/07` on [printed p. 404](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=404),
rows **23–24** and **26–46**. The **Marine** note belongs to John S.
Russell, row **24**; row **25**, John A. Russell, is in Box 667.
Row **33** prints **Wima**, not Wilma. The latter was tested as a
search alias without changing the index.

## Findings

- **Chlorinda V. Russo.** The [May 1944 OSS board report](https://digitalcollections.hoover.org/objects/73269/oss-board-of-officers-report-on-arrival-at-naples)
  (printed p. **13**, entry **XLV**) records civilian employment at the
  **War Department, Office of the Chief of Engineers**, before her
  OSS work in Washington. It dates OSS entry to **September 1943**.
  The chronology supports the office as her likely immediate predecessor,
  but the report does not supply the payroll dates or earlier job title.
  Her secretarial duties and CAF-6 designation describe OSS service,
  not the War Department position.
- **Joseph P. Russo.** His [May 22, 1944 interview](https://digitalcollections.hoover.org/objects/73265/goodfellow-supplementary-interim-report-of-oss-board-of-offi)
  (p. **1**, entry **I**) records newspaper reporting at the
  **Bridgeport Sunday Herald** and then at **PM** in New York, before
  joining OSS in **March 1943**. A separate summary of the same inquiry
  corroborates the titles. March 1 is the date he reported joining OSS,
  not a newspaper departure date. No military service or civilian
  intervening employer is inferred.
- The board files’ indexed text links these two interviews to the
  [wartime interview index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=17),
  entries **478–479**. The catalogued original for the Naples report
  now lists on-site access; the entry was reviewed in the indexed text,
  not a newly downloaded facsimile. Neither printed OSS grade cell was
  filled in. Both **profiles** are now classified as civilian based on
  the first-person wartime records.
- **Charles J. Russhon.** The [Air Force history](https://www.afsoc.af.mil/News/Features/Display/Article/163717/007-the-spy-who-loved-spec-ops/)
  and a [firsthand reminiscence](https://www.cnac.org/jing_bao_journal_1998_october_november01.pdf#page=19)
  establish **Peekskill Military Academy** attendance. The Air Force
  account gives his earlier sound work at NBC and Republic Pictures
  and reports subsequent Army air service. The two employer records
  no longer use **1941** as a payroll end year; neither job’s departure
  date or order relative to the other is given.
- **Alexander P. Russo.** The [Navy art catalogue](https://www.history.navy.mil/our-collections/art/exhibits/conflicts-and-operations/wwii/a-vision-of-history/world-war-ii-navy-art-by-russo.html)
  records **1942 Naval Reserve enlistment** and a first Navy posting
  in **recruiting graphic art**. Pratt Institute remains student status,
  with no inferred departure year. The catalogue’s first-class
  specialist rating differs from the second-class grade printed here;
  there is no promotion or OSS transfer date in the checked sources.
- **Army comparisons.** Of **12** eligible fields, **4** exact names
  agree, **2** exact fields point to different names, **1** exact
  field misses, and **5** shorter comparisons miss. The accepted
  cards document entry for Robert W. Russell, William H. Russell,
  William J. Russell and Fred B. Russo. Their civilian fields describe
  sales, office-machine work, student status and driving, respectively;
  none names an employer or school. William H. Russell’s separate
  literal search saturated above **40** leads. It does not override his
  exact-field match or invalidate the other **22** searches. The
  John M. Russo and Pirto Russo field conflicts remain visible.

## Coverage and validation

Added **23** review attempts, **15** affiliations, **4** in-place
affiliation revisions, and **8** withheld leads. Box 668 dispositions:
**6** archival, **7** identity review, **5** temporal review,
**2** conflicts, **2** verified employer and **1** documented earlier
employer. No source rows, person links, duplicate groups or supersessions
were changed.

The checkpoint preserves **23,978** linked rows and **23,931** active
profiles. All have documented attempts, source inspections and
archival assessments, not complete histories. It has **44,297** attempts,
**16,198** citations and **9,448** distinct cited documents.
Verified named employers: **816** (**3.4098%**); verified affiliations:
**2,180** (**9.1095%**); requiring archival review: **11,685**. See
[all coverage, status and confidence counts](research_coverage.md).

Repeat import, SQLite integrity and foreign keys and the automated
**200**-profile audit passed. The Python suite ran **1,455** tests;
the database-dependent skip passed separately. All **23** staged
profiles matched SQLite, and all **21** targeted browser checks passed
across desktop, phone and tablet.

The static build rendered **26,217** routes, preserved every route from
the current release, and matched all **23,931** direct profiles and
**10** former profile URLs. Internal links resolved; **55,633**
distinct external destinations were inventoried, not all fetched.
The privacy scan found **0** unexpected matches in **26,289** files.
The manifest verifies **67** assets (**199,773,103** bytes), SHA-256:
`ec99a25880438acd02cd1d6aa9fcf1e05aa63045dbe2299e7155a60a68ba49b0`.

The public [Batch 1403 release](release_batch_1403.md) is unchanged.
This is a staged research checkpoint, not a new Pages deployment.

Replay on a private copy of the Batch 1403 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box668-closeout_batch-1404_2026-12-05.json
```

Next: **Box 669**, **27** visually checked filings on printed p. **405**,
rows **1–27**. The first comparison pass returned **4** exact name
agreements, **1** exact conflict, and **4** misses (including the two
shorter comparisons). No Box 669 results have been imported.

Cross-box follow-up: the board index separately lists **James W.
Russell**, 1st lieutenant, at Algiers (p. **3**, entry **III**).
Obtain that interview before matching it to the Box 667 filing:
the common name and rank alone do not resolve the prior candidate pool.
