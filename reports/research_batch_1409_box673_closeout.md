# Batch 1409: Box 673 documentary review

Visually checked **27** filings from
[printed p. 407](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=407),
rows **4–30**, at `230/86/40/01`. The notes cells are empty. The raw and
normalized index values, row-to-person links, and duplicate groups are
unchanged. One derived person identity status and 27 identity notes changed.

## Findings

- **Richard G. Salomon.** The [MGH staff history](https://data.mgh.de/databases/mghmit/bin/emp_db_search.xql?id=pnd116767294&v=mgh)
  distinguishes his 1907–1914 staff position from later editorial
  contributions, and the Hamburg Colonial Institute from the subsequent
  University of Hamburg. The staff history documents the Warburg teaching
  appointment but not whether it was paid. The
  [Hamburg archival study](https://hup.sub.uni-hamburg.de/oa-pub/de/catalog/download/112/ebook/580?inline=1#page=75)
  documents the Avignon records project, not a salaried archival appointment.
  [Felix Gilbert](https://hist268.blogs.brynmawr.edu/files/2020/02/Gilbert.pdf#page=6)
  documents his concurrent teaching at Bryn Mawr and Swarthmore during
  the 1937/38 and 1938/39 academic years. The existing Kenyon and Bexley
  Hall entries remain separate; no immediate predecessor is asserted.
- **Lily Salz.** University of Wisconsin regents' minutes name a
  [French and Italian graduate assistant in 1943](https://asset.library.wisc.edu/1711.dl/6LB5IHLXSG6EQ83/E/file-cd1d9.pdf?dl=#page=33)
  and a [part-time French instructor in 1944](https://asset.library.wisc.edu/1711.dl/MOFU2NO6M777I85/E/file-3b668.pdf?dl=#page=43).
  The uncommon exact name is a plausible lead, not an independent link
  to the P-2 filing. The two roles are visibly qualified, temporally
  uncertain, and not counted as a verified pre-OSS employer.
- **Army and education.** Exact, unshared Army fields support Albert
  J. Salmon Jr.'s reserve entry, and the earlier Army records of Joseph
  W. Salvage Jr. and Daniel Salvatore. The reserve card does not date
  activation. Three occupation codes do not identify employers.
  Salvage's federal-service dates do not date his tenure in the 258th
  Field Artillery. Robert A. Saltzstein's 1934 Michigan graduation is
  recorded as education; his documented legal career is postwar.
- **Conflicts.** Ten full-field probes yielded three name agreements,
  six substantive name disagreements and one miss. The shorter field
  did not return a match. Of the disagreements, Joseph C. Salvatore's
  literal lead differs by one digit and lacks another independent
  link; Angelo Salvaggio's conflicting full-field card is postwar.
  No uncorroborated card supplied a public occupation.

## Coverage and QA

Saved **27** attempts, added **16** affiliations and revised **1**.
Box dispositions: **13** archival review, **6** conflicts, **4**
identity review, **3** temporal review, and **1** documented earlier
employer. The checkpoint has **44,419** attempts, **16,295** citations
and **9,506** distinct source documents.

All **23,978** index rows are linked and all **23,931** active profiles
have assessed archival status and a documented source inspection.
Verified named employers remain **816** (**3.4098%**). Verified
affiliations reach **2,186** (**9.1346%**). **11,628** profiles have the
requires-archival-review status. These are distinct coverage measures;
a documented source inspection does not complete every profile.
[Full statuses and confidence counts](research_coverage.md).

Repeat import, SQLite integrity and foreign keys, and the stratified
**200**-profile audit passed. The Python suite ran **1,455** tests
with one database-dependent skip, which passed in a separate run
against the checkpoint. All **24** targeted desktop, phone and
tablet tests passed. The Pages base-path build preserved prior routes
and verified **23,931** direct profiles, **10** legacy routes and
**26,246** HTML files. All internal links resolved; **55,696**
external URLs were inventoried, not all fetched. The public audit
found no unexpected full service identifiers across **26,318** artifacts.

The staged manifest verifies **67** assets (**200,695,690** bytes),
SHA-256 `a7af0deccab214c78afd51076155eb91f4f85895609eda3d29e0042a39b41df7`.
The live Pages release is still [Batch 1403](release_batch_1403.md).

Replay on a private copy of the Batch 1408 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box673-closeout_batch-1409_2026-12-05.json
```

Next: **Box 674**, **18** visually checked filings on p. **407**,
rows **31–46**, and p. **408**, rows **1–2**. The preliminary Army pass
has **5** full-field agreements, **1** disagreement, **2** misses and
**1** comparison-only shorter-field miss. No Box 674 evidence was imported.
