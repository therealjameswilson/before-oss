# Batch 1395: Box 659 documentary review

Reviewed **23** filings at archival location `230/86/39/06`:
[printed p. 399](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=399),
rows **31–46**, and [printed p. 400](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=400),
rows **1–7**. Checked the names, ranks, box and location against
renderings that omit the protected serial column.

## Findings

- **James N. Rosenau.** [USC’s biography](https://dornsife.usc.edu/news/stories/in-memoriam-james-rosenau-86/)
  documents Lincoln School attendance from 1933 to graduation in 1942,
  followed by a year at the University of Wisconsin. [Princeton’s
  memorial](https://paw.princeton.edu/memorial/james-n-rosenau-57)
  independently supports the OSS identification. The matching
  [Army card](https://catalog.archives.gov/id/1263923) agrees with USC
  on his birth year, Pennsylvania nativity and student status. It
  dates Army entry to **May 25, 1943**. The previous profile had put
  his later OSS job in the immediate-predecessor field; the revised
  profile puts his Army entry in earlier affiliations. His last
  regular Army posting and OSS transfer date remain unverified.
  Neither school is an employer claim.
- **George F. Rose.** The Army card agrees on the initialized name
  and exact nonshared field. It dates Army entry to **March 3, 1942**
  and gives a general [bookkeeping and cashier
  category](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171).
  It neither specifies which job he did nor names a workplace.
  **Albert Rose** and **Howard A. Rose** have exact nonshared matches
  dated **September 19, 1942** and **March 3, 1943**. Albert’s broad
  [transportation category](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  and the two Army entries are qualified: no workplace, unit or
  transfer date was established. Howard’s occupation field does
  not support a specific role.
- **Irwin M. Rosenberg.** The exact unshared printed field retrieves
  a differently named Army record. The literal Irwin M. Rosenberg
  Army card disagrees by six digits. The conflict is public, but
  neither card supplies this profile’s work history.
- **Cornelia B. Rose** remains unlinked to the [Arlington Historical
  Society’s Cornelia B. Rose Jr.](https://arlhist.org/cornelia-b-rose-jr/).
  That biography does not date the county appointment or establish
  an OSS link. **Louis F. Rosemire’s** single exact-name Army candidate
  lacks a comparable field or independent corroboration. Both leads
  are withheld. Earlier Cairo transcript citations for **Krisanthe
  Rose** and **Telphi Rose** remain in place; the [Hoover collection
  pointer](https://digitalcollections.hoover.org/objects/65227/millard-preston-goodfellow-papers)
  was checked separately from the item scan, which did not reopen.

## Coverage and validation

Added **23** attempts, **6** net public affiliations and corresponding
claims, **1** public identity-conflict claim, and **2** withheld
identity leads. The Army-to-OSS correction reuses the existing
Rosenau affiliation and claim identifiers. Box dispositions:
**8** archival review, **8** identity review, **3** temporal review,
**1** conflict, **1** occupation-only, **1** completed and **1**
verified-employer. No new named employer was proved in this box.

The working checkpoint links **23,978 / 23,978** printed rows to
**23,931** active profiles, all with a documented research attempt,
source inspection and archival assessment. The ledger contains
**44,072** attempts, **15,993** citations and **9,329** unique cited
documents. **813** profiles have verified named employers
(**3.3973%**), **2,161** have verified affiliations (**9.0301%**),
and **11,788** have an explicit archival-review disposition.
Named-employer affiliation records across active profiles by
claim confidence: **92 confirmed**, **1,015 high**, **397 medium**,
**3 low**, **4 conflicting**, **1 unresolved**. These are affiliation
counts, not unique people or a count of claims in the public build.
There are **717** possible duplicate groups and **10,216** identities
still classed as unresolved. See [coverage](research_coverage.md)
for the full status and claim-confidence distributions.

Repeated import and SQLite integrity and foreign keys passed. The
printed fields, row-to-person mappings and supersession table are
unchanged; six reviewed links gained new identity assessments.
All **23** new profile projections and the implemented checks on
**200** stratified profiles passed. Verified **67** public assets
(**198,080,667 bytes**); **69** files scanned for identifier leakage
had no unexpected full matches. Manifest SHA-256:
`29407fb605fed072924b0bded05404ac48f66842d333d1f0d8aeae06306fea62`.

Astro built **26,194** routes under `/before-oss`. All **23,931**
profiles and **10** legacy redirects matched the static projection,
and every internal link resolved. The checker inventoried **55,539**
external URLs; it did not re-fetch all of them. The Python suite ran
**1,420** cases; the one case skipped pending an ingestion database
passed separately. All **15** targeted browser checks passed at
desktop, phone and tablet sizes.

This is a staged checkpoint. The independently checked
[public website](https://therealjameswilson.github.io/before-oss/)
remains on Batch 1389.

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box659-closeout_batch-1395_2026-12-05.json
```

Next: **Box 660**, **22** filings on printed p. **400**, rows **8–29**.
