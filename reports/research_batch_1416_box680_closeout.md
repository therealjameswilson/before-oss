# Batch 1416: Box 680 documentary review

Visually checked all **30** filings at `230/86/40/02`: rows **28–46**
on [p. 410](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=410)
and rows **1–11** on [p. 411](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=411).
The location changes between rows 27 and 28. No printed identifier
or spelling was rewritten, and no existing profile link was changed.

- **Anthony Scariano.** His [University of Illinois Springfield memoir transcript](https://www.yumpu.com/en/document/view/22997839/anthony-scariano-memoir-university-of-illinois-springfield)
  describes a Capitol Police appointment in June 1939 and earlier
  cleaning work for meals at Burnham City Hospital. His account
  also names Hanley's restaurant, with exact duties and pay unclear.
  National Youth Administration typing and a placement at the
  Geological Survey are recorded separately from his contributions
  to *The Daily Illini*, where employment was not established. His
  Senate elevator stint does not identify a separate payroll
  office. His George Washington University study, Quantico
  candidate training, and December 1942 Army induction are
  distinct milestones. The memoir distinguishes his prewar
  Washington employment from later Washington jobs, which the
  legislative memorial does not always date precisely. No
  exact final civilian job or OSS appointment date was assigned.
- **Charles H. and Charles W. Sawyer.** A protected full-field
  comparison links the indexed W. value to the name Charles H.
  in the Army intake data and in a cited wartime memorandum.
  [NARA's account](https://text-message.blogs.archives.gov/2014/07/21/monuments-man-charles-sawyer-i/)
  directly distinguishes H.'s Army intake on June 21, 1943,
  the May 12, 1944 MFA&A posting, and the December 13, 1944
  OSS transfer, and identifies the Worcester Art Museum as the
  civilian employer from which he took leave. The competing W.
  filing stays separate and flagged; it does not inherit the
  museum, Harvard studies, or other work. The exact full field
  remains private.
- **Alan M. Scaiff / Alan Magee Scaife.** A
  [July 1942 trade notice](https://www.electronicsandbooks.com/edt/manual/Magazine/B/Broadcasting%20US/BC-1942/1942-07-27-BC%20%5B60%5D.pdf)
  substantiates his Gulf Oil work; the
  [1943 Carnegie roster](https://iiif.library.cmu.edu/file/MIN_1943_006_043_07151943/MIN_1943_006_043_07151943.pdf)
  corroborates Army status. The notice is not a job start date,
  and the roster does not establish when he left Gulf Oil.
  Gulf Oil remains a documented employer on the Oil Companies
  page rather than an asserted last civilian employer.
- **Vincent J. Scamporino.** The
  [Middletown commemoration](https://middletown.granicus.com/MetaViewer.php?clip_id=2946&meta_id=107951&view_id=2#page=8)
  names Emilio Daddario as a brief law-practice colleague.
  [Wesleyan's finding aid](https://archives.wesleyan.edu/repositories/2/resources/279)
  dates Daddario's start to summer 1942. Neither proves a named
  law firm, a final practice date, or government employment
  from Scamporino's War Department application. Boston
  University Law School was a place of study, not an employer.
- **Other Army checks.** The 19 eligible fields produced nine
  literal agreements, the Sawyer middle-letter conflict, two
  materially different names, two full-field misses and five
  shorter misses. A one-digit Frank Scaffidi lead with the same
  intake date is not independent identity evidence. Nine
  intake occupation groups add context without establishing jobs
  at named employers or proximity to OSS service. Pantelli
  Scaravelaci's Firemen category was not carried over to the
  unnumbered Pateli Scarveliaci filing.

## Coverage

Added **30** attempts, **30** affiliations, **30** claims and **30**
citation records, and corrected **5** existing affiliations.
Box outcomes: **8** archival reviews, **9** temporal reviews,
**6** identity reviews, **3** conflicts, **2** earlier-employer
statuses, **1** occupation-only status and **1** verified-employer
status.

The checkpoint contains **44,585** attempts, **16,446** citations and
**9,568** distinct source documents. All **23,978** source rows are
linked. All **23,931** in-scope profiles have a logged research
attempt, source inspection and archival assessment. Verified coverage
is **818** named employers (**3.4182%**) and **2,196** affiliations
(**9.1764%**). **11,553** profiles have archival review as their
primary research status. Coverage does not imply that each case is
resolved. [Full status and confidence counts](research_coverage.md).

## Verification and replay

SQLite integrity, foreign keys and the automated 200-profile audit
passed. Repeated imports produced identical counts. A two-way
comparison found no changes to source fields other than identity
evidence, or to row-to-person membership and link status.

The Python suite ran **1,482** tests with one checkpoint-dependent
skip; that case passed separately against the populated database.
All **108** targeted browser cases passed across desktop, phone,
and tablet, including **30** accessibility checks; one legacy
student-status assertion passed on a focused rerun after correction.
The staged `/before-oss` build produced **26,257** HTML routes and
retained all previous routes, including **23,931** direct profiles in
**26** shards and **10** legacy redirects. All internal links
resolved; **55,738** external URLs were inventoried, not all fetched.
The identifier audit found no unexpected matches in **26,329**
artifacts. All **67** manifest assets verified (**201,888,211**
bytes); manifest SHA-256:
`27c205cb81013abcb3e4bdee45f552ae6365bdeb9c0db34bd63e30d13b2941e5`.
This was a staged build, not a Pages deployment.

Replay on a private copy of the Batch 1415 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box680-closeout_batch-1416_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: **Box 681**, 25 filings, p. 411 rows 12–36 at
`230/86/40/02`. Compare the Scantz and Schantz jackets across the
box boundary without changing either indexed spelling.
