# Batch 1396: Box 660 documentary review

Reviewed all **22** filings at `230/86/39/06` on
[printed p. 400](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=400),
rows **8–29**. Checked rendered names, grades, box and location
without the protected serial column.

## Findings

- **Franz Wilhelm Rosenthal.** [Bruna Soravia’s archival
  biography](https://intellettualinfuga.com/api/files/29%20ago%202024%2C%2015-rls1sadzlj-ARTN_ENG_ROSENTHALFranz_agg.pdf#page=6)
  identifies the **Landschulheim Florenz** in Fiesole in **1936** and
  the **Lehranstalt für die Wissenschaft des Judentums** in Berlin.
  The [linguistic biographical project](https://www.zflprojekte.de/sprachforscher-im-exil/index.php/katalog-m-z/r/398-rosenthal-franz)
  dates Berlin to **1937–1938**. His Warburg-supported research
  collaboration in England is a separate affiliation, not a Warburg
  job; Soravia distinguishes initially unpaid work from the later
  outside grant. **Hebrew Union College** remains his last documented
  civilian employer, supported by [Yale](https://news.yale.edu/2003/04/15/memoriam-franz-rosenthal-87),
  [Iranica](https://www.iranicaonline.org/articles/rosenthal-franz/),
  and Soravia’s citation of the 1941 employer certification (AJA
  MS-30, Box 9, Folder 34). The matched
  [Army card](https://catalog.archives.gov/id/1263923) dates entry to
  **May 17, 1943**. Soravia puts Army basic training as a cook in
  New Jersey before the **Army Specialized Training Program in New
  York**, the latest documented affiliation before OSS. The campus,
  program dates, and direct transfer order are not established.
- **John Max Rosenfield.** [Harvard](https://news.harvard.edu/gazette/story/2017/04/john-max-rosenfield-89/)
  and the [Smithsonian](https://archive.asia.si.edu/research/freer-medal/default.asp)
  document attendance at the University of Texas at Austin before
  Army service. That is not employment. The Army reserve card has
  an exact protected-field match but its birth-year code disagrees
  with the Smithsonian biography. The older identity claim now
  acknowledges this and is rated high rather than confirmed. The
  unverified exact Army date and enrollment end year are not
  published as facts.
- **Army intake categories.** Arthur J. Rosenblatt (retail management),
  Eliott H. Rosenblatt (insurance sales, Army spelling **Eliot**),
  Sven H. Rosendahl (machinery oiler) and Leslie Rosenzweig (student)
  have matching cards. These are qualified intake categories, not
  named employers, schools, exact jobs or verified immediate
  predecessors.
- **Withheld leads.** A cultural archive describes an OSS photographer
  named Sam Rosenberg but does not bridge the CAF-6 filing or supply
  a pre-OSS employer. Julius A. Rosenfeld’s exact-name Army candidate
  differs by one digit and lacks corroboration. Martin P. Rosenmeyer
  Jr.’s field points to an unreadable name and invalid date; no Army
  role can be derived from that entry. The official roster identifies
  1st Lt. Francis C. Rosett but does not bridge him to a name-only
  enlisted card. The two CAF-4 Rosenfeld rows remain separate.

## Coverage and checks

Added **22** review attempts, **12** new public affiliations and
corresponding claims, **1** evidence conflict, and **4** withheld
leads. Four previously published affiliations and one identity claim
were updated under their existing IDs. Box dispositions: **9**
archival review, **6** temporal review, **5** identity review,
**1** completed, **1** verified employer. The earlier named
teaching posts do not add a new person to the verified-employer count.

The checkpoint contains **23,978** linked printed rows, **23,931**
active people with documented attempts and source inspections,
**44,094** attempts, **813** with verified named employers,
**2,161** with verified affiliations, **11,778** with an explicit
archival-review disposition, **16,009** citations and **9,339**
unique cited documents. Named-employer affiliation records by
confidence: **92** confirmed, **1,017** high, **397** medium, **3**
low, **4** conflicting, and **1** unresolved. See [coverage](research_coverage.md)
for all-claim confidence counts and the full disposition table.

Repeat import, SQLite integrity and foreign keys passed. The
printed fields, row-to-person mappings and supersessions did not
change. Validated all **22** projected filings and the automated
checks on **200** stratified profiles. The release audit records
static site, redaction and deployment verification separately.

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box660-closeout_batch-1396_2026-12-05.json
```

Next: **Box 661**, **32** filings across p. **400**, rows **30–46**,
and p. **401**, rows **1–15**.
