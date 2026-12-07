# Batch 1556: Box 819 documentary review

Reviewed **24** printed filings at **230/86/42/07**,
p. 492 rows **17–40**. The protected comparison
found **4** concordant Army records and **7** misses
(**4** exact fields and **3** padded leads).
**14** filings had separate literal name leads;
none was capped. No people or source rows were merged.

- **Fitch Watkins, Eldon D Watson and Oscar L Watson.**
  The [Army enlistment file](https://catalog.archives.gov/id/1263923)
  dates their entry to November 1941, March 1941 and
  November 1940, respectively. These are earlier Army
  affiliations, not exact pre-OSS assignments. The
  driver and carpenter codes do not name employers;
  the Oscar Watson record supplies no usable occupation.
- **Allyn R Watson.** The 1943 Army reserve record
  supplies student status, not the name of a school,
  an attendance interval or an active-duty date.
  The former point date is not retained as a civilian
  separation date.
- **Fred S Watson Jr. and Harvey R Swarts.** The
  [Watson filing](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=492)
  and the [Swarts filing](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=457)
  share a protected value. No concordant Army card
  resolves the conflict. The two filings and people
  remain separate pending comparison of both original
  personnel jackets.
- **Tom J Watson.** Institutional histories identify
  [Thomas J. Watson Sr.](https://www.ibm.com/history/thomas-watson-sr)
  and [Thomas J. Watson Jr.](https://www.ibm.com/history/thomas-watson-jr)
  as distinct executives. A [1942 Roosevelt Library register](https://www.fdrlibrary.org/documents/356632/390886/official_num_b.pdf/eb26e075-c032-4efb-81e9-83975e7eb6ea#page=142)
  separately records an item for Lt. Thomas J. Watson
  Jr. No independent evidence links either candidate
  to the indexed filing. No IBM employment is assigned.

Queue outcomes: **3** occupation-only, **12** needing
identity review, **8** chiefly archival, and **1**
conflict. Oscar Watson still needs a dated earlier
work or unit source, notwithstanding the Army entry.

## Verification and continuation

The bundle reproduced byte for byte and reimport did
not add duplicate attempts. Two independent imports
and the export input agreed across **10** tables.
All six outside-box checks passed. **1,820** Python
tests and the **200-profile** structural audit passed.
The staged data included all **24** Box 819 profiles
and preserved the scoped distinctions above.
All **67** manifest assets matched and **69** public
artifacts contained zero unexpected protected
identifier matches.

[Coverage](research_coverage.md): **23,978** printed
rows linked to **23,930** active profiles. All active
profiles have documented source inspections and were
assessed for archival need; this does not mean every
original file was physically inspected. There are
**48,335** attempts, **847** verified-employer
profiles (**3.5395%**), **2,384** verified-affiliation
profiles (**9.9624%**), **10,004** chiefly archival
profiles, **19,427** citations and **10,793** distinct
source documents.

Claims attached to named employment or self-employment,
including all publication statuses: **117** confirmed,
**1,236** high, **441** medium, **16** low,
**8** conflicting and **2** unresolved.

This checkpoint is local. The hosted site remains
[Batch 1554](release_batch_1554.md), through Box 817.
Resume from `research/backups/batch1556-box819-audited.sqlite`.
SHA-256: `b2d6bf8aad22bf0476880878c4ca9739bd818f3a3d1a6083232e76a9b60333ba`.
Next: [Box 820](../research/box820-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box819-closeout_batch-1556_2026-12-07.json
```
