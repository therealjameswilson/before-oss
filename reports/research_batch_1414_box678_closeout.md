# Batch 1414: Box 678 documentary review

Visually checked all **25** Box 678 entries on
[printed p. 409](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=409),
rows **20–44**, at `230/86/40/01`. The raw and normalized index
fields and row-to-person membership are unchanged. Identity evidence
and follow-up guidance were refreshed. There was no merge.

- **Nicholas Saros.** The [Order of AHEPA history](https://ahepahistory.org/History-of-the-Order-of-AHEPA-1922-1972-George-Leber/part-III-chapter-six-the-years-1934-1939.html)
  lists him as an Elizabeth, New Jersey delegate to the **August 1937**
  Syracuse convention. The visually checked
  [November–December 1942 issue](https://ahepahistory.org/AHEPA-Magazines/1942-Ahepa-Magazines-Opt.pdf#page=184)
  lists him as **lieutenant governor** of the New Jersey district.
  The issue contents page confirms 1942 despite ambiguous OCR.
  These are fraternal affiliations, not an employment contract.
  His Army card dates intake to May 1943 and has the broad legal
  code. The [1946 AHEPA profile](https://ahepahistory.org/AHEPA-Magazines/1946-Ahepa-Magazines-Opt.pdf#page=137)
  reports resumed law practice. No evidence names his earlier law
  firm or shows that he was self-employed or that this was his last
  civilian job; the earlier classification was corrected in place.
- **Joseph F. Sartiano.** The
  [Infantry Museum roster](https://nationalinfantrymuseum.org/wp-content/uploads/2018/01/OCS-by-Name.pdf#page=53)
  identifies **class 257-43**. His obituary records Army service,
  Fort Benning OCS and commissioning before OSS recruitment. The
  **1996** roster column is induction, not OCS graduation.
  One February 1942 Army enlistment lead agrees on initialized name,
  birth year, state and music category, but is not linked by the
  officer field and remains qualified. The earlier accordion school
  and Silver Strings band are documented without an invented last
  working year, last employer, or named school.
- **Byron C. Sarvis.** The
  [KU departmental history](https://psychology.ku.edu/faculty-1938-1948)
  prints Byron Sarvis, Byron E. Sarvis and Bryon E. Sarvis in
  different years. The degree list and signed federal correspondence
  establish C., but the exact leave date, continuous appointment and
  immediate predecessor are unproven. The earlier professorship
  remains qualified, without a claimed final year.
- **Army comparisons.** Ten eligible full fields yielded **7**
  literal agreements, **1** materially different name (Sascavitz),
  and **2** misses. **4** shorter field probes missed. The closer
  Sascavitz candidate lacks the signed bridge required to attribute
  either candidate's occupation. The two Earl T-5 files remain
  distinct in their existing review group; a doubled-t surname
  candidate differs in six field positions. Two literal Saunders
  leads do not establish the indexed commission. Occupational
  categories for the matched people did not supply named employers
  or schools. Saul's Class of 1943 evidence stays qualified; no
  facts crossed to the separate civilian Edith Saull filing.

## Coverage and verification

Added **25** research attempts, **16** affiliations, and **23**
citation records; corrected **5** existing affiliations in place.
Box 678 statuses: **11** archival reviews, **6** temporal reviews,
**5** identity reviews, **1** conflict, **1** occupation-only result,
and **1** documented earlier employer.

The database now has **44,526** attempts, **16,390** citations
and **9,542** distinct source documents. All **23,978** source rows
are linked, and all **23,931** profiles have a documented attempt,
initial source inspection and archival assessment. **2,194**
have a verified affiliation (**9.1680%**), **816** have a verified
named employer (**3.4098%**), and **11,579** have archival review
as their main research status. [Full coverage and claim counts](research_coverage.md).

SQLite integrity and foreign keys passed. Both evidence imports
returned the same counts. The 200-profile automated audit passed.
The only row or link fields refreshed were entity-resolution evidence.

The `/before-oss` static build passed type checking and produced
**26,249** HTML routes, preserving all prior routes, **23,931**
direct profiles in **26** public shards, and **10** legacy redirects.
Every internal link resolved. **55,713** external URLs were inventoried;
they were not all fetched. The identifier scan found no unexpected
boundary matches across **26,321** artifacts. All **67** manifest assets
were verified (**201,410,208** bytes). Public manifest SHA-256:
`89a8cc1fe91aeb0c1d6c60acd2be39c741389e9dea47c8b1e35ac8b5d3611229`.
The **1,474**-test Python run passed with one database-dependent skip;
that test passed separately against the private checkpoint. All **60**
browser checks passed across desktop, phone and tablet: **24** from
Boxes 677–678, **6** older profile wording checks, and **30** axe
accessibility checks. This validation is for the staged build, not a
new Pages deployment.

The profile now distinguishes an unresolved **last** civilian employer
from absence of any employment evidence. For profiles with a
documented employment or self-employment entry elsewhere, the
question B panel points readers to that evidence instead of saying
no reliable employer has been identified. The data and analytics
thresholds have not changed.

To replay on a private copy of Batch 1413:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box678-closeout_batch-1414_2026-12-05.json
```

Next: Box **679**, **29** filings on p. **409**, rows **45–46**,
and p. **410**, rows **1–27**. Both printed boundaries were checked.
A preliminary comparison found six literal Army agreements, two
different-name exact-field leads, and six shorter-field misses.
Those leads are not imported as part of this batch.
