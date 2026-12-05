# Batch 1369: Box 633 documentary review

Reviewed **23** filings at **230/86/39/02**, printed p. **384**,
rows **10–32**. Rendered columns retain `Record`, `Honorab`,
`photogra`, `no first n`, and `see file`. The printed asterisk
for the incomplete Raoul filing remains intact. Neither clipped
`photogra` note was expanded into an occupation.

## Findings

- **Richard Raoul-Duval.** The [original 1939 San Francisco
  directory, printed p. 1070](https://archive.org/details/polkscrockerlang1939dire/page/1070/mode/1up)
  names him as a lawyer with **Tobin & Tobin**. That replaces the
  inference of self-employment from a 1938 classified listing.
  The directory establishes the firm in 1939, not a precise hire
  date, partnership, exclusive employer or last civilian job.
  The [1949 California Supreme Court counsel list](https://law.justia.com/cases/california/supreme-court/2d/34/580.html)
  is later corroboration only. A Hibernia directory lead is not
  assigned as an earlier bank job. The exact-field Army card has a
  one-character internal surname difference; it is not described
  as an exact name match and its chronology is not used in the
  published employer claim. The separate lieutenant filing remains
  linked to the [French Archives nationales inventory, 72AJ/1941](https://www.vd-communication.fr/wp-content/uploads/2022/06/exportIr_compressed-1.pdf#page=162),
  but does not inherit the law firm or Army card.
- **Joseph S. Ransmeier.** [Dartmouth's 1951 account](https://archive.dartmouthalumnimagazine.com/article/1951/12/1/the-faculty)
  dates his Vanderbilt teaching from 1940 but gives an end year
  that overlaps his Army service and Dartmouth appointment.
  The [1947 profile](https://archive.dartmouthalumnimagazine.com/article/1947/2/1/with-the-faculty)
  names both Vanderbilt and the Office of Price Administration
  without dating the latter. The revised claim retains the earlier
  verified **Vanderbilt University** employment, not a precise end
  date, an inferred leave arrangement, or a last civilian employer.
  The prior **Brookings Institution** fellowship remains separate.
  His Army card dates military entry to **1 April 1943**, not OSS
  recruitment or the sequence of his wartime assignments.
- **Robert E. Ransom and other conflicts.** The [Army file](https://catalog.archives.gov/id/1263923)
  has two cards with Robert E. Ransom's protected identifier:
  one matches the full name and one gives a different name.
  The earlier high-confidence identity claim is amended in place
  to flag the collision without assigning either date or occupation.
  The indexed conflicts for Thomas J. Ransom and Vincent P. Rao
  remain open, and Thomas J. Ranson keeps separate evidence.
- **Other matched entries and candidates.** Six unconflicted
  Army matches now have qualified chronological findings. Their codes
  cover broad sales, stock and bond sales, photographic processing,
  carpentry and an unspecified professional category; there is no
  unsupported occupation interpretation for Erwin E. Raphael's code
  993. The [Library of Congress Rapalyea file headings](https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1597)
  are leads, not proof of prewar Pan American employment for either
  filing. Michel Rapaport's candidate has documentary links to the
  Maritain papers and dated MoMA correspondence, but no independent
  match to his OSS filing. Dartmouth still supports Maurice H.
  Rapf's qualified freelance screenwriting claim, not a direct
  wartime transfer inferred from a colleague's service.

## Checkpoint and verification

Added **23** research attempts, **11** affiliations and **11**
qualified medium claims, with **24** net claim-to-source links,
**18** citations and **1** organization. Revised two affiliations
and four claims in place. Dispositions: **11** archival review,
**5** temporal review, **1** identity review, **3** conflicts and
**3** earlier employment findings (including the retained qualified
Rapf claim).

All **23,978** printed index rows remain linked to **23,932** active
profiles. All profiles have documented research attempts, source
inspections and archival assessments. **807** have a verified
employer (**3.3721%**), **2,103** a verified affiliation (**8.7874%**),
and **12,006** have archival-review status. There are **15,397**
citations and **9,006** distinct source documents. See the
[coverage report](research_coverage.md) for all statuses and
confidence counts. A documented attempt is not completed research.

SQLite integrity, foreign keys, immutable fields and row links, and
idempotent re-import passed. All seven [200-profile audit](profile_audit.md)
checks passed. Test discovery ran **1,285** tests; the private fixture
skipped there passed separately. The staged export has **16,005**
public claims and all **67** assets verified (**193,961,057 bytes**,
SHA-256 `6867f1861a7e46ddc6ba83d639829aa2b6a3541410129fa313fca0d8e091ba68`).
Direct public projection checks passed, and the scan found no
unexpected full identifiers in **69** public artifacts. No production
site build or deployment was performed in this batch; the public
site remains at the [Batch 1360 release](release_batch_1360.md).

Resume from private `batch1369-box633-recheck.sqlite`, or replay
the reviewed bundle into a private copy of Box 632:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box633-closeout_batch-1369_2026-12-05.json
```

Next: **Box 634**, **44** filings at **230/86/39/02**, p. **384**
rows **33–46** and p. **385** rows **1–30**.
