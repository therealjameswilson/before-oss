# Batch 1443: Box 707 documentary review

Visually reviewed **20** printed filings, Elizabeth Shoop through
Shirley Shropshire, at `230/86/40/05`:
[p. 425 rows 36–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=425)
and [p. 426 rows 1–9](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=426).
The printed data and person memberships did not change.
Nine existing identity evidence annotations were updated.

## Documentary decisions

- **Max Shoop.** The [original firm letterhead](https://fraser.stlouisfed.org/files/docs/historical/frbny/strong/strong_640_4_american_lawyers_in_ny_1914-1927.pdf#page=32)
  names Shoop under **Sullivan & Cromwell** on **October 17,
  1925** in New York; the source image is 32, not 31.
  [Wieviorka's archival history](https://doi.org/10.4159/9780674970373)
  describes the later Paris practice and wartime liaison.
  The precise date of the Paris appointment and firm
  separation are not established, so the unsupported
  1941 endpoint was removed. The firm remains the last
  documented civilian employer, not the immediate predecessor.
- **Henry Shore.** The [December 1935 engineering byline](https://www.worldradiohistory.com/Archive-IRE/30s/IRE-1935-12.pdf#page=39)
  names **RCA Communications, Inc.** The [1937 patent](https://patentimages.storage.googleapis.com/5a/ae/a8/922ef24fbc3302/US2095717.pdf#page=2)
  identifies a different relationship with the parent
  Radio Corporation of America as assignee, not proof of
  payroll there. The [original archival chronology](https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full#page=4)
  ties the RCA specialist to OSS and uses Major rather than
  the index's Lieutenant Colonel. The candidate remains
  high-confidence; no promotion or personal transfer
  order is inferred.
- **Myron Shpur.** The [January 1939 Ukrainian Weekly](https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1939-03.pdf#page=4)
  names him elected president of the **Ukrainian Youth Club
  of Wilkes-Barre** for 1939. The name and city are consistent
  with the [institutional and work chronology in his obituary](https://www.washingtonpost.com/archive/local/1995/06/01/psychoanalyst-leslie-schaffer-dies-at-age-69/3ee0eca3-4d16-49de-b4a3-2bc28e5337c8/).
  This is an earlier civic affiliation, not a salary or
  employer. His War Department civilian job remains documented
  before Army service. The exact August 1942 intake does not
  establish the civilian role's actual end date.
- **Frederick Charles Shrady.** The [Monuments Men and Women
  Foundation biography](https://www.mmwf.org/monuments-men-and-women/frederick-shrady)
  reports full-time painting before enlistment, not an
  employment contract or proven self-employment. It separately
  documents education at Choate, the Art Students League,
  the Orléans fine-arts school and New College, Oxford, plus
  painting apprenticeship under Yasushi Tanaka. None is
  presented as employment. The July 1943 Camp Upton post
  is Army service of unresolved relation to his brief OSS
  assignment. His later sculpture career is not backdated.
- **Army comparisons.** **Seven** exact name agreements and
  one miss across **eight** eligible fields. Nine filings
  produced bounded literal candidates; none saturated.
  The transportation, mining and stock-clerk groupings
  identify no specific employer. The two student groupings
  identify no school. Robert F Shreves records a Reserve
  event, not active-duty reporting. No missing earlier role
  was inferred from any group or miss.

## Coverage and QA

Added **20** saved reviews, **21** affiliations and **21**
claims (**13** high; **8** medium), **22** citations and **7**
distinct documents. Four existing affiliations and eight
earlier claims were revised. Re-importing did not increase
counts. SQLite integrity, foreign keys and the automated
**200-profile** stratified audit passed.

Box 707 dispositions: **8** primary archival reviews, **5**
temporal reviews, **3** identity reviews, **2** verified
employers, **1** documented earlier employer and **1**
occupation-only profile. The full checkpoint has **23,978**
linked rows and **23,930** profiles, with **45,272** logged
attempts, **17,080** citations, **9,813** distinct documents,
and **11,136** cases primarily awaiting archival review.
Verified named employer profiles are **824** (**3.4434%**),
one fewer because Shrady's work is retained as an occupation,
not proven self-employment. Verified affiliations are **2,246**
(**9.3857%**). Linkage, attempts, first source inspection and
archival assessment cover **100%**; none implies that all
historical questions were resolved. See [full status and confidence counts](research_coverage.md).

## Site and resume

The staged Pages build contains **26,307** HTML files
(**26,306** indexed routes plus 404), with five routes added
and none lost. All **23,930** profiles match the **26** shards;
all **11** legacy redirects and internal links resolve.
The link check inventoried **55,931** external URLs, not
individually fetched. The verifier matched **67** assets
(**206,733,843** bytes), and the privacy audit found no
unexpected identifier matches in **26,379** artifacts.
Manifest SHA-256:
`a0bd34c33445e40d73eb3135962ec1b3d93d060d69707bbe2a20587f3172de1b`.

Static checks and all **1,588** Python tests passed.
All **186** selected desktop, phone and tablet browser
checks passed, including **30** axe accessibility checks.

Batch 1443 is staged, not deployed. The live
[Batch 1438 release](release_batch_1438.md) and
[Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were verified again.

Replay using a private copy of the Batch 1442 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box707-closeout_batch-1443_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 708](../research/box708-opening_2026-12-06.md), **22**
filings from Marshall E Shroyer through Helen K Shynn.
