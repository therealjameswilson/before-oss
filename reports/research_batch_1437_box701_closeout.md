# Batch 1437: Box 701 documentary review

Visually checked all **34** filings from Lyman A Shaw to Stephen J
Shefchuck at `230/86/40/05`, [p. 422 rows 20–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=422)
and [p. 423 rows 1–7](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=423).
All printed rows, raw fields, rank spelling, box, location and person
memberships remain unchanged. Seven existing source-row evidence
annotations changed. The reviewed Charles W Shearer pair shares a
nonshared protected field and one person entity; both printed rows
remain. The two Clyde and two Douglas G Shearer rows are separate
profiles. No studio employer was assigned by name alone.

## Documentary findings

- **Paul Cushing Sheeline:** the [May 1941 student notice](https://www.thecrimson.com/article/1941/5/31/council-nominates-45-for-1941-1942-elections/)
  identifies him as a Harvard student and *Crimson* editor. A
  [class of 1943 interview](https://www.thecrimson.com/article/1993/6/8/heeding-the-call-of-reinhardt-pthe/)
  identifies him by full name as a former president of the paper.
  Neither an editorial role nor a nomination proves paid employment.
  The [February 1945 record, image 76](https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf#page=76)
  independently corroborates his lieutenant grade and Air Corps
  affiliation. The earlier accepted liaison-to-OSS attribution was
  revised in place, removing the unsupported precise transfer year;
  the 1945 paper does not state the transfer date.
- **Willard DeMont Sheeler:** the exact protected field and fully
  agreeing name document his **April 17, 1942** Army intake and a
  civilian transportation occupation category, not a named ticket
  agency. The [obituary](https://www.washingtonpost.com/archive/local/1998/08/18/obituaries/6d2822fa-8dd3-47c1-969a-596c91953033/)
  directly places wartime Harvard language study before joining OSS.
  The 1951 Cornell student listing does not date his earlier schooling.
- **Robert J. Shaw and John J. Shea:** exact protected comparisons date
  **November 3, 1942** and **February 26, 1942** intake, respectively.
  The Army card for Shea omits J, rather than supplying a competing
  initial; the wide literal search saturates and is not corroboration.
  The official [financial institution clerks](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
  and [driver](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  categories do not name the workplace, first posting or OSS entry.
- **Unresolved bridges:** Morgan C Sheehan's seven-digit field works
  only as a padded lead; its literal-name result is not an independent
  identifier. The 1916 same-name officer is not yet connected to the
  confirmed 1946 order for Lyman A Shaw. The Robert Bruce Sheeks
  sources document a specific Marine officer, but Yale’s finding aid
  lists the magazine proof separately from the OSS reports and does
  not resolve the initials-only filing. The specific speculative
  Douglas G Shearer and R B Sheeks candidates stay out of the public
  person notes and default aggregates.

## Database and coverage

Of **11** protected comparisons, **2** were exact field/full-name
agreements, **1** an exact field with compatible abbreviated name,
**1** an unaccepted padded lead and **7** misses. Bounded literal
comparison yielded leads in **16** rows and was saturated in **1**.
There are **33** new saved reviews, **8** new affiliations and their
claims (**5** high, **3** medium), **22** additional citation records
and **9** distinct documents. Two existing affiliations and three
associated claims were updated in place. A second import did not
increase totals. SQLite integrity and foreign keys passed.

The 33 person dispositions are **18** identity review, **1** temporal
review, **1** occupation-only, **11** primary archival review and
**2** completed affiliations reviews. The 11 archival-review profiles
include 12 printed filings. The whole checkpoint contains **23,978**
linked index rows, **23,930** active profiles, **45,132** attempts,
**16,937** citations, **9,753** distinct documents, and **11,210**
primary archival reviews. Linkage, first source inspection, research
attempt coverage and archival assessment remain **100%**, not full
historical research. **824** profiles have a verified named employer
(**3.4434%**); **2,244** have a verified affiliation (**9.3774%**).
See the [coverage report](research_coverage.md) for total confidence
and status counts and [profile audit](profile_audit.md) for the
automated stratified 200-profile review.

## Public projection and release

- **26,295** HTML files, including **26,294** directory-index routes
  plus 404; no prior route lost. All **23,930** direct profiles match
  the **26** public shards and **11** legacy redirects.
- All internal links resolve. **55,879** external URLs inventoried,
  not individually fetched. Independently verified **67** assets
  (**205,613,741** bytes) and audited **26,367** artifacts with zero
  unexpected protected-identifier matches.
- All **1,564** Python tests and static type checks passed. **130**
  of the original 132 browser checks passed, including **30** axe
  checks. Two regressions had a mistyped fixture URL, not a missing
  profile. The corrected Box 701 suite passed all **9** targeted
  desktop, phone and tablet checks, covering both failures.

Staged manifest SHA-256:
`d7760b3eba5c3c0dff91348ed76b481a7c0d58fcbfb97564a9fcf363cd25c3a0`.

Batch 1437 is staged, not deployed. The [Batch 1431 manifest](release_batch_1431.md)
and the [Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were independently rechecked. Previous draft build directories were
regenerated or removed to recover space; validated SQLite checkpoints,
manifests and verification logs remain.

## Resume

Replay on a private copy of the Batch 1436 checkpoint, then start
[Box 702](../research/box702-opening_2026-12-06.md):

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box701-closeout_batch-1437_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```
