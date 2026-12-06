# Batch 1422: Box 686 documentary review

Visually checked **29** Box 686 filings at `230/86/40/02`:
[p. 412 row 17](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=412),
[p. 413 row 46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=413),
and [p. 414 rows 1–27](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=414).
None has a printed note. The noncontiguous p. 412 Schexnayder
filing remains linked to the same person as the adjacent Box 682
Schexmayder filing. Neither row is removed or rewritten, and
[his obituary's Shell Oil work](https://www.legacy.com/us/obituaries/theadvocate/name/elwood-schexnayder-obituary?id=9213948)
remains postwar.

## Documentary decisions

- **Herman F. Scholtz.** The [1935 trade directory](https://www.histsyn.com/1980/01/directoryandchronicle1935part059.html)
  and [1936 edition](https://www.histsyn.com/1980/01/directoryandchronicle1936part058.html)
  name H. F. Scholtz as International Engineering's Bangkok
  manager. A [contemporary witness's memoir](https://pridi.or.th/th/content/2026/02/2778)
  separately identifies Scholtz building the Aranyaprathet railway
  on arrival in 1923 and later founding the firm. It places civilian
  internment and repatriation between the Thailand business and OSS.
  The directories do not date company formation or any end of ownership;
  the company history is organizational context rather than personal
  chronology. The named business stays the last documented civilian
  employer, not the immediate affiliation. The railway work is not
  attributed to a named employer.
- **John R. Schoemer Jr.** The [Hamilton account](https://www.hamilton.edu/about/history/half-century-annalists-letters/1935)
  says he worked as a law librarian while attending Fordham Law
  School. The [1938 Fordham mastheads](https://fordhamlawreview.org/wp-content/uploads/2011/07/Volume_07.pdf#page=2)
  identify him as associate decisions editor, not editor-in-chief.
  Neither source names the law-library employer. His law-firm
  association with Townley & Updike from 1939 is well supported, but
  the class account's long-ranging association and the independently
  dated OSS appointment do not establish the immediate handoff or
  last paid duties. The firm stays visible as an earlier employer;
  the unsupported final-employer claim is superseded with a logged
  review decision.
- **Richard T. Schoenberger.** The exact Army record dates July
  1942 entry. The [obituary](https://www.legacy.com/us/obituaries/mcall/name/richard-schoenberger-obituary?id=18099397)
  reports Quartermaster Corps and OSS service without dating the
  assignment sequence. The revised entry does not present Quartermaster
  duty as the immediate predecessor. It separately describes his
  Lehighton school graduation; the postwar business-school and Sears
  career are not projected backward. The modern Army Reserve profile
  under the same name is not a bridge to this WWII filing.
- **Protected comparisons.** There were **16** exact-field checks
  (**13** matches and **3** misses) and **4** shorter lead-only
  misses. Joseph W. Schneider's full field selects the **Jr.**
  Army name, not the five unsuffixed literal leads. William A.
  Schoepper's exact card is from **October 25, 1945**, after the
  [OSS dissolution date](https://www.archives.gov/research/military/ww2/oss/timeline);
  it is not used as his earlier service or occupation. Twelve matched
  intake cards yield **11** decoded civilian categories. Solomon
  Schneyer's code is **file clerks**, not stock clerks or a
  chiropody practice. Jerry Schoenbaum's reserve entry is not an
  activation date. None of these categories alone names an employer.

## Coverage and validation

Added **29** attempts, **28** affiliations, **28** claims,
**33** citation records and **one** review decision. Revised three
existing affiliations and three associated claims. Box outcomes:
**8** primary archival, **5** identity and **9** temporal reviews;
**5** occupation-only outcomes; **1** documented earlier employer
and **1** remaining verified-employer status.

All **23,978** records link to **23,930** active profiles. All
active profiles have documented attempts, source inspections and
archival assessments. Those counts do not establish every person's
prehistory. The checkpoint holds **44,739** attempts, **16,588**
citations and **9,609** unique source documents. **819** people
have a verified named employer (**3.4225%**) and **2,216** have a
verified affiliation (**9.2603%**). **11,458** have primary
archival-review status. See [the exact counts and confidence breakdown](research_coverage.md).

SQLite integrity, foreign keys and the 200-profile automated audit
passed. Replaying both imports left one attempt per reviewed
filing, one review decision and the intended supersession. No
printed fields or source-to-person memberships changed.

The staged `/before-oss` build has **26,265** HTML routes,
with none lost. It retains **23,930** direct profiles in **26**
shards and **11** historical profile redirects, and adds Lehighton
High School. All internal links resolve. **55,767** external URLs
were inventoried, not all fetched. **67** manifest assets matched
(**202,949,526** bytes); SHA-256:
`bd52b9e2f24976e9a8dc20fd793918475345e38ca0e1072f97d465cbc53b99e0`.
The protected-identifier audit found no unexpected matches in
**26,337** public artifacts. The live site is still
[Batch 1417](release_batch_1417.md).

The Python suite ran **1,506** tests with one checkpoint-dependent
skip; that test passed separately against the populated checkpoint.
All **78** staged browser checks passed across desktop, phone and
tablet: **9** Box 686, **33** core, **6** analysis, and **30** axe
accessibility checks.

Replay on a private copy of the Batch 1421 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box686-closeout_batch-1422_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-review-decisions \
  research/box686-review-decisions_batch-1422_2026-12-06.csv
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 687](../research/box687-opening_2026-12-06.md),
**25** filings on p. 414 rows **28–46** and p. 415 rows **1–6**.
