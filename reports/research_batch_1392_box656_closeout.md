# Batch 1392: Box 656 documentary review

Reviewed all **24** Box 656 filings at location `230/86/39/05` in the
[NARA index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=398):
printed p. **398**, rows **4–26 and 28**. Karl Rohe (row 27) belongs to
Box 657 and was not counted.

## Findings

- **James Grafton Rogers.** [Yale’s mastership register](https://guides.library.yale.edu/c.php?g=296064&p=1976297)
  and [presidential files](https://ead-pdfs.library.yale.edu/2762.pdf#page=55)
  put him at Timothy Dwight College in **1935–1942**. The [CIA history](https://www.cia.gov/readingroom/docs/CIA-RDP90-00708R000600120001-0.pdf#page=176)
  links the distinctive full name to Donovan’s 1942 recruitment.
  The [State Department appointment register](https://history.state.gov/departmenthistory/people/rogers-james-grafton)
  separately records his earlier service as Assistant Secretary of State,
  **1931–1933**. Yale is a documented employer. A direct transfer from
  Yale is not asserted without exact dates or a signed appointment.
- **Sverre B. Rogne / Rockne.** The [Norwegian War Sailor Register](https://krigsseilerregisteret.no/en/sjofolk/657504)
  explicitly gives both spellings. The nonshared Box 653 Army match
  corroborates Norwegian birth and age. A [January 1943 photograph](https://digitalcollections.hclib.org/digital/collection/MplsPhotos/id/69129/)
  and [Denver’s roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=594)
  corroborate the 99th Infantry affiliation under Rogne. Both printed
  entries remain visible; the former Rockne profile redirects to Rogne.
  The register documents earlier service as messboy aboard D/T Liss
  and a later engagement aboard M/S Pleasantville, but does not identify
  a contractual employer or show that Pleasantville was his last civilian
  assignment. The older ship-as-employer claim is retained privately
  as rejected and both engagements remain in the public history as
  civilian merchant-fleet affiliations. The 99th Infantry’s place in the
  OSS transfer sequence remains uncertain.
- **Six exact Army matches** have intake dates and coded civilian
  occupations. Preston Rogers’s April 1942 intake predates formal OSS;
  the five other intake dates are later, so the relation to OSS is
  qualified. None names a civilian employer or first Army unit.
  Two exact-field matches disagree with the printed names. George A.
  Rogers Jr. has a separate exact-name Army card one digit away, which
  is a lead, not a resolved identifier. No Robert M. Rogers name candidate
  was within three digits. The two Martin R. Rogers filings (P-5 and 2D
  LT) remain separate. A same-surname Mansfield school principal was
  Glenn G. Rohleder, not William S.

## Coverage and validation

**24** documented attempts added. **16** net new database claims
include the supported Rogne–Rockne relationship; the existing 99th
Infantry claim was revised in place. The public projection gained
**15** net claims after the rejected employer claim was removed.
Box dispositions: **7** archival review, **7** identity review, **6**
temporal review, **2** conflicts, **1** occupation-only and **1** verified
employer. These are review outcomes, not completed prehistories.

The working checkpoint has **23,978** linked printed rows and **23,931**
active profiles. It has **44,001** documented attempt records, **15,938**
citations and **9,303** distinct cited source documents. Named-employer
coverage stays at **811** (**3.3889%**): Yale adds one; the ship correction
removes one. Verified affiliation coverage rises to **2,154** (**9.0009%**).
All active profiles have a recorded attempt, source inspection, and
archival assessment; **11,823** are specifically marked
`requires_archival_review`. See the [coverage report](research_coverage.md)
for the full confidence and status breakdown.

SQLite integrity and foreign keys passed. Round-trip replay preserved
every printed field and moved exactly one approved link. The stratified
**200**-profile audit passed its implemented checks. The staging
verification checked all **24** cohort profiles, the alias redirect,
and **67** manifest assets (**197,669,801 bytes**). No unexpected
full service identifier appeared in **69** public artifacts. Manifest
SHA-256:
`72433462de2a3d2af4f51e256bca26dcfb9cbc48924d080ff1619228886bca4d`.
The Python suite ran **1,405** tests, with the one ingestion-dependent
test passing separately against the private checkpoint. The Astro static
build under `/before-oss` emitted **26,188** routes. The build included
**23,931** matching profiles and **10** stable redirects. All **72**
targeted desktop, phone and tablet browser checks passed, including
the alias redirect and axe accessibility checks. All internal links
resolved. External URLs were inventoried; this batch did not re-fetch
the entire external link inventory.

This is a staged research checkpoint, not the public release. The
[live Batch 1389 site](https://therealjameswilson.github.io/before-oss/)
still has **810** verified named employers and **2,150** verified
affiliations; the served manifest matches release commit `b66f171`.

Replay on a private copy of the preceding checkpoint, in order:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box656-closeout_batch-1392_2026-12-05.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-review-decisions \
  research/entity_review_decisions_batch-1392_2026-12-05.csv
```

The visual intake for **Box 657** verified **31** printed filings on
pp. **388**, **398** and **399**, including the out-of-sequence Herbert
G. Reller filing on p. 388. The next batch will examine that identity
conflict and the displaced P-3 characters on Charlene Roland’s row
(preserved in the raw text and normalized grade, not in the raw rank
field). No employment decisions for Box 657 were imported here.
