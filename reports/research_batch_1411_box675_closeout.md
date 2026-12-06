# Batch 1411: Box 675 documentary review

Checked all **22** filings on
[printed p. 408](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=408),
rows **3–24**, at `230/86/40/01`. Raw and normalized index values, row-to-person
assignments and duplicate-group membership remain unchanged.

- **Oliver J. Sands Jr.** A [signed OSS letter](https://nara-media.s3.amazonaws.com/presidential-libraries/roosevelt/fdr-fdrmrp/mr0438.pdf#page=2)
  establishes the exact expanded name, suffix, rank and association
  by May 31, 1944. The [published biographical account](https://smallwarsjournal.com/jrnl/art/oss-influence-early-us-special-forces-forgotten-ones)
  reports earlier Army Reserve Field Artillery service and two
  schools. It does not supply an activation date, a direct transfer,
  enrollment dates or a paid appointment. These three historical
  affiliations are qualified, and a much earlier bank attribution
  is not assigned to this person.
- **Nichol M. Sandoe Jr.** The [August 1943 Dartmouth list](https://archive.dartmouthalumnimagazine.com/article/1943/8/1/washington)
  corroborates OSS affiliation by publication. The
  [college's career account](https://archive.dartmouthalumnimagazine.com/article/1949/2/1/sandoe-appointed)
  explicitly says he interrupted his studies for OSS. The immediate
  affiliation remains student status, not paid Dartmouth employment.
- **Clemens M. Sandresky.** The exact Army field gives **H**, consistent
  with **Harold** in the [obituary](https://www.legacy.com/us/obituaries/winstonsalem/name/clemens-sandresky-obituary?id=25922581);
  the printed **M** is preserved. The 1941 Army intake, Fort Bragg
  and Princeton training are separate. The
  [1937 college notice](https://archive.dartmouthalumnimagazine.com/article/1937/4/1/glee-club-on-tour)
  supports an announced student performance, and the pre-Army
  Harvard studies are bounded to 1938–1941 in the archived scholarly
  account. An actor-category code is kept visible as a coded observation,
  not evidence of a theater employer.
- **Army comparisons.** Seven full-field probes produced two exact
  names, one disagreement on the middle initial, three other name
  differences and one miss. A shorter comparison also missed. **Leo
  Sanders** and **John H. Sandstrom** have unresolved conflicts with
  the full fields and separate one-digit literal leads. **Ole B.
  Sandtory / Sandtorv** is treated as a probable identity; the Norwegian
  discovery lead did not yield an inspectable item-level source.
  No maritime employer has been assigned. The matched **Robert J.
  Sander** card groups filling-station and parking-lot attendants;
  it does not identify an oil company.

## Coverage

Saved **22** research attempts, added **11** affiliations and revised
**2**. The Box 675 statuses are **7** archival reviews, **7** identity
reviews, **3** temporal reviews, **2** conflicts and **3** completed
protocols. A completed protocol does not necessarily identify a named
employer. The checkpoint holds **44,459** attempts, **16,328**
citations and **9,521** distinct source documents.

All **23,978** index rows remain linked. All **23,931** active profiles
have an attempt, source inspection and recorded archival assessment.
Verified named-employer coverage is **816** (**3.4098%**); verified
affiliation coverage is **2,187** (**9.1388%**). **11,606** profiles
have the requires-archival-review status.
[Full status and claim counts](research_coverage.md).

## QA and publication

Repeat import, SQLite integrity and foreign keys, and the stratified
**200**-profile audit passed. The Python suite ran **1,462** tests;
its one ingestion-dependent skip passed against the private checkpoint.
All **21** Box 674–675 browser checks passed on desktop, phone and tablet.
The Pages base-path build verified every prior route plus one new
ensemble page: **26,247** HTML files, including **23,931** matching
direct profiles and **10** former profile paths. All internal links
resolved; **55,703** external URLs were inventoried, not all fetched.
No unexpected service identifiers were found in **26,319** artifacts.

The staged manifest covers **67** assets (**200,943,395** bytes),
SHA-256 `3fa1786543f42c18d12a02e2b103c12ad931a97c39eb3364f5f42ff81c627769`.
This checkpoint is staged; [Batch 1410](release_batch_1410.md) remains
the live site.

Replay on a private copy of the Batch 1410 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box675-closeout_batch-1411_2026-12-05.json
```

Next: **Box 676**, **17** visually checked filings on p. **408**,
rows **25–41**. The preliminary full-field comparison gave eight
name agreements, one substantive disagreement and one miss. No
Box 676 results were imported into this checkpoint.
