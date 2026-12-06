# Batch 1415: Box 679 documentary review

Visually checked all **29** filings at `230/86/40/01`: rows
**45–46** on [printed p. 409](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=409)
and rows **1–27** on
[p. 410](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=410).
The raw and normalized index data and row-to-person membership
did not change. Existing archival priorities were preserved, except
that the unresolved Anthony Savino note now receives critical review.

- **Joseph Savoldi Jr.** An [Associated Press report](https://dailyiowan.lib.uiowa.edu/DI/1930/di1930-11-23.pdf#page=3)
  documents his **November 22, 1930 contract with the Chicago Bears**;
  the [NFL season roster](https://www.nfl.com/sitemap/html/rosters/1930/chicago-bears)
  corroborates the team. This is a verified earlier employer, not
  a claim about his last civilian job. The
  [Notre Dame review](https://archives.nd.edu/Football/Football-1930.pdf#page=28)
  is separate evidence of student athletics. Contemporary
  [February](https://oregonnews.uoregon.edu/lccn/sn90066132/1942-02-06/ed-1/seq-6.pdf#page=1)
  and [May](https://oregonnews.uoregon.edu/lccn/sn99063812/1942-05-19/ed-1/seq-5/)
  1942 reporting documents professional wrestling; a match report
  does not name his employer or date his final match or OSS entry.
- **Carleton N. Savage.** The
  [fraternity memorial](https://www.kdrarchives.com/wp-content/uploads/2019/01/KDR_QUILL_SCROLL_VOL_85_NO_4_NOV_1979.pdf#page=17)
  describes a geology job connected to the Panama Canal after his
  1940 degree. Its agency name is anachronistic: the
  [federal decision](https://www.gao.gov/products/b-197052-1)
  identifies the Panama Canal Commission as new in 1979, while
  [RG 185](https://www.archives.gov/research/guide-fed-records/groups/185.html)
  records several predecessor bodies. No specific earlier agency
  was assigned. Colby remains a verified earlier employer in
  **1943–44**; a precise departure, an uninterrupted handoff, and
  last-civilian status are not established. The Colby catalogue
  record was accessible, but its download returned HTTP 403 and was
  not treated as proof of a faculty listing.
- **Peter Sauro.** The [NARA archivist](https://text-message.blogs.archives.gov/2017/10/17/the-office-of-strategic-services-and-the-simcol-operation-in-italy-october-1943/)
  dates Army entry to **March 10, 1941** using the named OSS file.
  A literal Army lookup agrees on that date. The date is kept
  separate from commissioning, which occurred later. The confirmed
  earlier Essex County Park Commission position is retained.
- **Thomas and Anthony Savino.** Thomas's exact unshared Army
  field agrees with the
  [University of North Texas roster](https://texashistory.unt.edu/ark:/67531/metadc2331674/m2/1/high_res_d/OH_1303.pdf#page=44)
  and the published biographical account. This raised the link from
  high confidence to confirmed without relinking the row. The Army
  route-worker category names no workplace. The printed **Hollas**
  annotation belongs to Anthony's separate filing; it is not
  recorded as an alias or carried over to Thomas or Robert Saville.
- **Other Army checks.** Eight eligible full fields produced six
  literal agreements and two different-name conflicts, retained for
  Savarese and Sawasa. Six shorter field probes missed. Richard
  Savage's card documents reserve entry, not activation. George
  Savelli's names appear on two compiled unit rosters without a
  personal identifier bridge to either. No employer was invented
  for a grouped Army occupation.

## Coverage

Added **29** research attempts, **15** affiliations, and **26**
citation records; corrected **3** existing affiliations in place.
Box dispositions: **12** archival reviews, **6** temporal
reviews, **6** identity reviews, **2** conflicts, **2** documented
earlier employers and **1** verified-employer status.

The checkpoint has **44,555** attempts, **16,416** citations,
and **9,553** distinct source documents. All **23,978** source
rows are linked, and all **23,931** profiles have a documented
attempt, initial source inspection, and archival assessment.
There are **2,195** profiles with a verified affiliation
(**9.1722%**) and **817** with a verified named employer
(**3.4140%**). **11,567** profiles have archival review as their
primary research status. [Exact status and claim counts](research_coverage.md).

## Verification and replay

SQLite integrity, foreign keys, and the 200-profile automated audit
passed. Two imports produced identical counts. Identity-evidence
fields were refreshed; the only link-status change was Thomas
Savino's documented upgrade to confirmed.

The **1,478**-test Python run passed with one database-dependent skip,
which passed separately against the checkpoint. All **39** targeted
browser checks passed across desktop, phone and tablet.
The staged `/before-oss` build produced **26,250** HTML routes,
including **23,931** direct profiles in **26** shards and **10** legacy
redirects, and retained all earlier routes. Internal links all resolved;
**55,722** external URLs were inventoried, not all fetched. The identifier
scan found no unexpected boundary matches in **26,322** artifacts. All
**67** manifest assets verified (**201,567,985** bytes); manifest SHA-256:
`f688f2fbe455a6936a82fc08c9115427d3d5ebdda84494683fbd7502acda784b`.
This validates a staged build, not a Pages deployment.

The profile summary now says that earlier work is documented when
the evidence supports it but neither the immediate affiliation nor
last civilian employer is established. This preserves the difference
between a missing endpoint and no employer evidence.

Replay on a private copy of the Batch 1414 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box679-closeout_batch-1415_2026-12-06.json
```

Next: **Box 680**, **30** filings on p. **410**, rows **28–46**,
and p. **411**, rows **1–11**. The printed location changes to
`230/86/40/02` at the first Box 680 row; both boundaries were inspected.
Preliminary Box 680 Army checks found nine literal agreements,
one middle-initial difference, two different-name field conflicts,
two full-field misses, and five shorter-field misses. These leads
were not imported in this batch.
