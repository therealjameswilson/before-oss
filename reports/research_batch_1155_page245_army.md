# Batch 1155 — Page 245 Army and identity review

This working checkpoint adds **18** first reviews: **17** need
further identity review and **1** has conflicting sources. It
adjudicates **12** Army candidates: **10 probable**, **1 rejected**,
and **1 conflicting**. None of these candidates produced a public
employment, occupation, or affiliation claim. No profile was
merged or given a terminal negative result.

- **John F. Kelly and John F. Kelley:** The two printed filings on
  pages 245 and 244 share a protected field. The Army return gives
  Kelley, not Kelly; the corrected census finds **105** Army
  entries with John F. Kelly. Both profiles remain separate in
  the same possible-duplicate group. Box 397 must be checked for
  signed identifiers and a defensible cross-reference.
- **Jerrold T. Kelly:** The exact protected field returns a
  substantially different Army name. The only exact given-name and
  surname entry has another middle initial, and the postwar
  architectural lead supplies no bridge. The candidate is
  rejected without changing the index.
- **William B. Kelly:** The [Ghost Army roster](https://ghostarmy.org/roster/William-B-Kelly/)
  supplies a same-name lead, but its birth year differs from the
  field-matched Army entry. Neither the unit nor the civilian
  category was attached. The exact name and field warrant further
  investigation, not a settled affiliation.
- **John F. Kellogg:** The [follow-up layout review](research_batch_1156_reserve_correction.md)
  verified that the exact-field Army entry was an Enlisted Reserve
  Corps card and removed the earlier apparent birth-year anomaly.
  A [December 1943 University of
  Rochester roster, PDF image 12](https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=12)
  calls a same-name serviceman a major; this filing prints
  corporal. Neither the college nor the Army student category was
  attributed to the indexed person.
- **Thomas Kelly (two filings) and Thomas W. Kelly:** The two
  unsuffixed filings remain in their existing possible-duplicate
  group with distinct person IDs. Neither was merged with the
  other or with the separately initialized row.

The review checked the private comparisons against the pinned
[Army Enlistment Records corpus](https://catalog.archives.gov/id/1263923)
and the corrected name census. Protected fields remain private.
All **671** Python tests, the **200-profile** sample checks, and
SQLite integrity and foreign-key checks passed.

| Measure | Working database | [Published release](release_batch_1154.md) |
| --- | ---: | ---: |
| Printed rows preserved and linked | 23,978 (100%) | 23,978 (100%) |
| Profiles with a saved attempt | 22,033 (92.0612%) | 22,014 (91.9818%) |
| Verified named employers | 688 (2.8747%) | 688 (2.8747%) |
| Broader verified affiliations | 1,610 (6.7271%) | 1,609 (6.7229%) |
| Assessed for archival follow-up | 20,783 (86.8383%) | 20,767 (86.7714%) |
| Awaiting a first review | 1,900 | 1,919 |

There are **19** saved first outcomes on page 245 out of **46**
printed rows. The [full coverage report](research_coverage.md)
gives the status and confidence counts. Resume from the private
`research/backups/batch1155-page245-army.sqlite` checkpoint.
The original-folder follow-up specified here remains open.
