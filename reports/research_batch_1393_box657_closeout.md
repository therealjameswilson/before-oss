# Batch 1393: Box 657 documentary review

Reviewed **31** printed Box 657 filings, at archive location
`230/86/39/05`. The cohort consists of [p. 388, row 22](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=388),
[p. 398, rows 27 and 29–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=398),
and [p. 399, rows 1–11](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=399).
The out-of-sequence Herbert G. Reller record is included. William
S. Rohleder (p. 398, row 28) remains in Box 656.

## Findings

- **Kenneth Romney Jr.** A January 4, 1943, [Broadcasting trade notice](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-01-04-BC.pdf#page=32)
  identifies **WMAL in Washington, D.C.** as the station where Romney
  worked as news editor before Army induction. The protected-field Army
  match dates entry to October 1942. H. R. Baukhage’s [1946 column](https://newspapers.swco.ttu.edu/bitstreams/7117c5b6-4cc8-4a7c-83ca-e7aa0761ee55/download#page=4)
  identifies his colleague as Kenneth Romney Jr. and places OSS in the
  latter part of his service. The January notice also places Romney at
  **Fort Stevens, Oregon**, after induction. WMAL is the last documented
  civilian employer; Fort Stevens is an earlier Army posting, not a
  demonstrated direct predecessor to OSS. Neither a parent broadcast
  network nor an exact start date at WMAL was inferred.
- **Serafino Romualdi.** Four existing claims now cite Cornell’s
  [accessible Kheel Center collection guide](https://ilgwu.ilr.cornell.edu/collectionGuides/internationalAffairs.html)
  alongside their original documentation: the newspaper role, ILGWU
  employment, the Free Italy Committee assignment, and the Office of the
  Coordinator of Inter-American Affairs Labor Division assignment.
  Cornell’s [current collection pointer](https://guides.library.cornell.edu/latinxlabor/Romualdi)
  identifies deposit 5459 and the new catalog location. Neither proxy access
  nor an unexamined archival file is represented as direct evidence.
- **George F. Rohrlich.** The [1942 professional announcement](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/BF89B798DFEA80DC4E2DB04F4E2EC9E9/S0003055400046189a.pdf/personal_and_miscellaneous.pdf#page=6)
  names his Sweet Briar appointment but calls him only “formerly of”
  Brookings. The latter remains a verified institutional association,
  not paid employment or a dated predecessor to OSS. The
  [German Historical Institute guide](https://www.ghi-dc.org/fileadmin/publications/Ref-Guides/rg24.pdf#page=122)
  points to the 1939–1997 Rohrlich papers at UAlbany for follow-up.
- **Army and negative evidence.** The Army comparison returned **17**
  hits across **20** eligible fields (including both comparison-only
  padded misses). **Emmett E. Rohrbaugh**, **James V. Roland**, and
  **Edward J. Rolka** have exact 1941 records with unnamed farmhand,
  shipping/receiving and general repair categories. Later Army cards
  support qualified broad work or student categories without identifying
  civilian employers, schools or the OSS entry date. Karl Rohe and
  Thomas A. Rollo have only 1946 matches; Fedencio/Fidencio Romero’s
  field match is dated December 1945. None of those three yielded a
  pre-OSS role. The printed Herbert G. Reller field retrieves Herbert
  G. Roller. Sam V. Romeo’s exact field retrieves Harold Burdette;
  a separate card for Sam V. Romeo differs by one digit. Both
  conflicts remain open. The alternate cards for Reller, Romeo,
  Cecil Rollow, and Edwin Romanoski remain private leads only.
- **Charlene Roland.** The original places P-3 in the middle-initial
  column. The raw row text and normalized grade preserve it; it
  is not a middle initial or evidence of an earlier job.

## Coverage and validation

Added **31** documented attempts and **23** public affiliations and
claims (**8 high**, **15 medium**), plus **4** private low-confidence
identity leads. Revised **5** existing claims in place. Box
dispositions: **12** archival review, **8** temporal review, **3**
identity review, **3** occupation-only, **2** conflicting, **2**
verified-employer and **1** documented-earlier-employer.

The working database has **23,978 / 23,978** linked printed rows and
**23,931** active profiles with documented attempts, source inspections
and archival assessments. The ledger has **44,032** attempt records,
**15,959** citations and **9,313** distinct cited source documents.
Named-employer coverage is **812 / 23,931** (**3.3931%**), and verified
affiliation coverage is **2,158 / 23,931** (**9.0176%**). Another
**11,809** profiles specifically remain in archival-review status.
See the [coverage report](research_coverage.md) for the confidence
and status totals. An initial inspection is not a completed prehistory.

Repeat import, SQLite integrity and foreign keys passed. All printed
fields, source-to-person mappings and redirects remained intact. The
implemented checks in the **200**-profile audit and all **31** cohort
projections passed. Staging verified **67** manifest assets
(**197,863,835 bytes**); the identifier audit found no unexpected
full service identifiers in **69** artifacts. Manifest SHA-256:
`680d5e09f83d87af950738705e1b1e9289031c9812abfca929823fce813bcc23`.
The audit also caught a fixed template date in the page-bundle helper.
The helper now accepts the actual access date. This bundle corrects
the **17** Batch 1392 source dates by stable ID and sets all **21**
new source dates to **2026-12-05** (New York); original citations reused
from Batch 818 keep their earlier date.

The Astro build emitted **26,190** static routes under `/before-oss`.
All **23,931** matching profiles and **10** stable redirects passed
the route audit, and all internal links resolved. The **55,529**
external URLs were inventoried, not all re-fetched.
The Python suite ran **1,411** tests; the one ingestion-dependent
case passed separately against the private checkpoint. All **six**
targeted browser checks passed across desktop, phone and tablet,
including the WMAL/Fort Stevens separation, printed citation date,
and previously reviewed Rogne alias redirect.

This is a staged research checkpoint. The
[public website](https://therealjameswilson.github.io/before-oss/)
remains on Batch 1389 (**810** verified named employers and **2,150**
verified affiliations); its served manifest still matches `b66f171`.

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box657-closeout_batch-1393_2026-12-05.json
```

Visual intake is complete for **Box 658**, **17** filings on p. **399**,
rows **12–22** and **25–30**. The two intervening Roosevelt filings
belong to Box **243**. Next is to review the printed Emmett Roorbach
against Box 657’s Emmett E. Rohrbaugh without equating their names,
and verify the Roosevelt and Roper pre-OSS chronologies.
