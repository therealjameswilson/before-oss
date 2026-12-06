# Batch 1417: Box 681 documentary review

Visually checked all **25** filings on
[printed p. 411](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=411),
rows **12–36**, at `230/86/40/02`. The next box begins at row 37.
Leland L. Schaefer alone has the printed note **French**. It remains
an index note, not an inferred citizenship or military branch.

- **Kurt P. Schaffenberge / Kurt P. Schaffenberger.** His
  [autobiographical account and interview](https://www.kenmeyerjr.com/uploads/5/5/7/8/55780583/comiccrusader15.pdf#page=22)
  document work in an unnamed machine shop during summers at Pratt
  Institute and then about a year at Jack Binder’s Englewood studio
  before Army induction. [Ken Bald’s account](https://twomorrows.com/media/AlterEgo55Preview.pdf#page=7)
  corroborates the studio; [wartime reporting](https://306bg.us/stars/ss21apr43.pdf)
  corroborates the full spelling and initialized name. Binder is now
  a high-confidence last civilian employer. The work on Fawcett
  characters at Binder is not direct employment by Fawcett. Kurt
  distinguished the 1st Special Service Company, later Army
  training-art work, and OSS. The Army remains the probable immediate
  affiliation; no official art-unit name or transfer day was found.
- **Franklin J. Schaffner.** The
  [Franklin & Marshall exhibition](https://www.fandm.edu/stories/archives-intern-directs-displays-for-alumnus-filmmaker.html)
  documents his diploma and student theater work, not a paid job.
  The [Directors Guild account](https://www.dga.org/craft/dgaq/issues/2003-summer-2020/legacy-franklin-schaffner)
  places Navy amphibious service before OSS. That evidence does not
  establish the last vessel or an immediate transfer date, nor is
  a reported plan to study law proof of Columbia enrollment.
- **Raymond B. Schantz.** The exact-field Army comparison applies
  to the Box 681 filing only. The
  [January 7](https://www.buchananlibrary.org/files/16e0b5fc6/1943-01-07_BCR.pdf#page=1)
  and [April 8, 1943](https://www.buchananlibrary.org/files/8f21c5e9f/1943-04-08_BCR.pdf#page=8)
  issues of the *Berrien County Record* place him at Camp Foster
  with Company D, 763rd Military Police Battalion, after Camp McCoy.
  Whether this assignment preceded or overlapped OSS is unknown.
  The Box 680 Scantz filing retains its own profile and does not
  inherit this work.
- **Chester A. Scerra and John R. Schaaf.** The Army intake records
  date entry to October 1942 and May 1943, respectively. Chester's
  matching birth year, [New York State Senate account](https://www.nysenate.gov/newsroom/articles/2010/james-l-seward/time-honor-our-veterans?page=7)
  and [obituary](https://www.iocovozzifuneralhomes.com/obituaries/chester-scerra)
  substantiate the identity upgrade. Neither identifies his boot
  or shoe employer. Schaaf’s
  [obituary](https://www.ohalloranmurphy.com/obituary/John-Schaaf)
  names a family business but does not date his own work there
  before service. The sheet-metal group does not establish it.
- **Names and occupational groups.** The public
  [Columbia biography](https://www.law.columbia.edu/news/archive/professor-oscar-schachter-1915-2003)
  and the law professor's [oral testimony](https://www.ralphbuncheinstitute.org/un-intellectual-history-project/PDFs/Schachter.pdf#page=4)
  do not link him to the unnumbered Oscar Schachter filing. The
  literal Army candidate has a different birth year; neither
  career is attributed to the indexed person. One near-field
  Charles W. Schad candidate still lacks a second identifier.
  Five exact Army agreements, three full-field misses and one
  shorter-field miss were reviewed. The coded route work,
  bookkeeping or non-bank cashier work, and clinician group
  name no employer or last job.

## Coverage and replay

Added **25** attempts, **15** affiliations, **15** claims and **24**
citation records, and corrected **4** existing affiliations. Box
outcomes: **10** archival reviews, **8** identity reviews, **6**
temporal reviews and **1** verified-employer status.

The checkpoint contains **44,610** attempts, **16,470** citations and
**9,581** unique source documents. All **23,978** source rows are
linked. All **23,931** profiles have a logged research attempt,
source inspection and archival assessment. Verified coverage is
**819** named employers (**3.4223%**) and **2,199** affiliations
(**9.1889%**). **11,539** profiles have primary archival-review
status. [Exact status and confidence counts](research_coverage.md).

SQLite integrity, foreign keys and the 200-profile automated audit
passed. Replays produced identical counts; the two-way comparison
found no changed source fields other than identity evidence or
row-to-person memberships. The only link-status change was Chester
Scerra’s documented upgrade to confirmed.

Replay on a private copy of the Batch 1416 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box681-closeout_batch-1417_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: **Box 682**, 27 filings, p. 411 rows 37–46 and p. 412
rows 1–16 and 18, at `230/86/40/02`. The printed box on
p. 412 row 17 is **686**, not 682.
