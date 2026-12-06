# Batch 1397: Box 661 documentary review

Reviewed all **32** filings at `230/86/39/06` on
[printed p. 400](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=400),
rows **30–46**, and
[printed p. 401](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=401),
rows **1–15**. Names, printed grades, and archive fields were
cross-checked from renderings that exclude the protected serial column.

## Findings

- **Malcolm Leviatt Rosholt.** Two [Wisconsin](https://cdm17556.contentdm.oclc.org/digital/api/collection/findingaids/id/867/download#page=2)
  and [Missouri](https://files.shsmo.org/manuscripts/kansas-city/K0389.pdf#page=1)
  archival descriptions document a career from mill work and
  college into journalism. His youth work at his grandfather’s
  mill is separate from one spring of work at an unnamed Eagle
  River sawmill. Spokane College and St. Olaf College are student
  affiliations. The finding aids put his first China Press period
  in **1931–1937**; [Rosholt’s own photo caption](https://hpcbristol.net/visual/ro-s001)
  places him at the China Press night desk in summer **1940**.
  Neither uninterrupted employment through 1940 nor a separate
  rehire is established. **China News Service** remains his last
  documented civilian employer. The **1942** commission is
  separate from his liaison role in the Fourteenth Air Force,
  [organized in March 1943](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196654/AFmuseum/china-operations/).
  No precise OSS transfer or earlier unit assignment was proved.
- **Harry A. Rositzke.** His [June 1939 article](https://www.cambridge.org/core/journals/language/article/abs/vowellength-in-general-american-speech/06A9F913DF238E9F5895B5F17DF764C5)
  gives the University of Rochester affiliation, its [April 1942
  review](https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1942/20-4/1942_April.pdf#page=9)
  gives the title **English instructor**, and its [December 1943
  service roster](https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=12)
  lists him as an Army lieutenant. The July 1942 Army card is
  qualified: the compatible name, birth cohort, nativity and college
  teaching do not make his printed officer number a comparable
  enlisted field. Earlier Harvard and University of Omaha teaching
  in the [published obituary](https://www.washingtonpost.com/archive/local/2002/11/07/harry-rositzke-dies/955c40af-92e7-495b-8264-3ba89c50e90f/)
  has no individual appointment dates. The Hamburg fellowship is
  study, not employment.
- **Barbara B. Rositzke.** The [1943 Rochester directory](https://www.libraryweb.org/rochcitydir/images/1943/1943q-r.pdf#page=39)
  supports a qualified identification and film-assistant role.
  It does not establish that the role preceded OSS or ended in
  1943. The old prewar label and implied end date were removed.
- **Army comparisons.** Nine exact nonshared fields have compatible
  names. Earlier entries for Andrew Roskos and Otto H. Ross show
  general office clerk and post-office clerk categories without
  named employers. Andrew’s card records reserve entry, not
  activation. The exact fields for Chester J. Rosinski and Anthony E.
  Ross disagree on name. Each has a literal-name alternate differing
  by one digit; neither alternate was attributed. Joseph M. Rosia’s
  padded comparison is a low-confidence lead, not a field match.

## Coverage and validation

Added **32** attempts, **25** new public affiliations with
corresponding claims, **3** public conflict claims, and **4**
withheld identity leads. Five existing affiliations and their claims
were revised under their stable IDs. Box dispositions: **9**
archival review, **9** identity review, **9** temporal review,
**2** conflicts, **2** occupation-only and **1** verified-employer.
The lower archive-status count reflects more specific dispositions,
not proof that the other records no longer need examination.

The working checkpoint links **23,978 / 23,978** printed rows to
**23,931** active profiles. All profiles have a documented attempt,
source inspection and archival assessment. The ledger records
**44,126** research attempts, **16,032** citations and **9,353**
unique cited documents. **813** profiles have verified named
employers (**3.3973%**); **2,163** have verified affiliations
(**9.0385%**); **11,758** are specifically in archival-review status.
Named-employer affiliation records by confidence: **92 confirmed**,
**1,017 high**, **399 medium**, **3 low**, **4 conflicting**,
**1 unresolved**. See the [coverage report](research_coverage.md)
for all claim-confidence and disposition counts.

Repeat import, SQLite integrity and foreign keys passed. Printed
fields, row-to-person mappings and supersessions are unchanged.
All **32** public cohort projections and the implemented checks on
**200** stratified profiles passed. Verified **67** assets
(**198,469,529 bytes**). Full production identifier scan:
**26,272** artifacts, zero unexpected full service-number matches.
Manifest SHA-256:
`7891358d81abf0e58b9e020cd8e610c52966e0ac59423b4b58b30b922302272e`.

The staged Astro build rendered **26,200** routes under `/before-oss`.
All **23,931** static profiles and **10** legacy redirects matched
the public projection and all internal links resolved. The checker
inventoried **55,557** external URLs, not all re-fetched. The Python
suite ran **1,430** cases; the single ingestion-dependent case
passed separately. All **18** targeted browser checks passed across
desktop, phone, and tablet.

The [public website](https://therealjameswilson.github.io/before-oss/)
still serves the independently verified Batch 1396. This checkpoint
is staged for the next public release.

Replay on a private copy of the prior checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box661-closeout_batch-1397_2026-12-05.json
```

Next: **Box 662**, **20** visually checked filings on printed
p. **401**, rows **16–35**.
