# Batch 1403: Box 667 documentary review

Reviewed all **20** filings at `230/86/39/07` on
[printed p. 404](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=404),
rows **4–22** and **25**. The rendered box and location columns put rows
**23–24** in **Box 668**, so those rows were left intact for the next
review. The public evidence and working crops omit full Army identifiers.

## Findings

- **Louis Ruppel.** The [1933 Treasury roster](https://fraser.stlouisfed.org/files/docs/publications/treasar/AR_TREASURY_1933.pdf#page=17)
  and [1934 Official Register](https://www.govinfo.gov/content/pkg/GOVPUB-CS1-f544444744bcea292a5cb0d9dc952d39/pdf/GOVPUB-CS1-f544444744bcea292a5cb0d9dc952d39.pdf#page=33)
  document his earlier appointment as deputy commissioner in the Treasury
  Bureau of Narcotics. [Contemporary trade coverage](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1942/1942-09-07-BC.pdf#page=11)
  establishes his earlier political reporting for the **New York Daily
  News**, managing editorship of the **Chicago Times**, publicity
  directorship at **CBS**, and move to **Crowell-Collier**. A
  [1939 notice](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1939/1939-01-01-BC.pdf#page=15)
  gives December 28, 1938 for the CBS appointment. The **New York
  American** and **New York Journal** jobs are qualified because the
  dates come from a [retrospective biographical reprint](https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1949-03.pdf#page=73).
  Crowell-Collier is still the best-supported last civilian employer.
  The [January 1943 trade notice](https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1943-01.pdf#page=7)
  specifies first lieutenant in the **Marines**. This supports but does
  not date the Marine-to-OSS handoff; no expected duty is treated as
  an actual assignment.
- **Robert F. Rushin.** The [wartime personnel recommendation](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=108)
  corroborates his name and rank, not his civilian employer or the date
  he left it. The [1963 Summit Herald](https://www.digifind-it.com/summit/DATA/newspapers/herald/1963/1963-01-24.pdf#page=5)
  named **Home Life Insurance** and reported a 1930 start. The
  [1970 issue](https://www.digifind-it.com/Summit/data/newspapers/herald/1970/1970-05-28.pdf#page=20)
  and [2000 Los Angeles Times article](https://www.latimes.com/archives/la-xpm-2000-sep-22-mn-25118-story.html)
  instead use **The Home Insurance Company**. Keep the earlier role
  qualified, publish the disagreement, and remove the unsupported 1943
  end year and both headline employer flags. Do not merge the corporate
  names or assume the 1930 start belongs to either with certainty.
  [The Library of Congress biography-file entry](https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1972)
  is a next archival lead, not an inspected photograph or caption.
- **Tom Rusdal.** The agreeing unshared Army field dates entry to
  **November 25, 1942**, without a first posting or OSS transfer order.
  The earlier tree-topping account and the [obituary](https://www.spokesman.com/stories/1997/jun/11/obituaries/)
  provide an occupation, not a named forestry employer. The nonspecific
  Army civilian code is not interpreted as tree-topping.
- **Other Army comparisons.** Four exact-field names agreed. Lawrence
  Ruppel and Arthur J. Russ Jr. have dated Army intake and broad driver
  and office-clerk categories. Andrew Ruscio's **October 1946** field
  agrees but is postwar and does not establish a pre-OSS occupation.
  The two Donald Russell filings still have name or initial conflicts.
  Of **four** shorter comparisons, three miss; the Ruscitti card's
  apparent birth cohort disagrees with the [cemetery transcription](https://www.interment.net/united-states/district-of-columbia/united-states-soldiers-and-airmens-home-national-cemetery/transcription/815.php?alpha=R&sort=za),
  which matches on name, branch and first-sergeant rank. The Army intake
  and civilian category from that shorter card remain unassigned.

## Checkpoint

Added **20** review attempts, **11** affiliations, **4** in-place affiliation
revisions and **7** withheld leads. Box 667 dispositions: **6** archival,
**7** identity review, **2** temporal review, **3** conflicts, **1**
occupation only and **1** verified employer. No printed records or
person identities were merged.

The checkpoint preserves **23,978** linked rows and **23,931** active
profiles, all with logged attempts, source inspections and archival
assessments. It has **44,274** attempts, **16,178** citations and
**9,435** distinct cited documents. Verified named employers: **814**
(**3.4014%**); verified affiliations: **2,175** (**9.0886%**);
explicitly requiring archival review: **11,699**. Verified employers
decreased by one because the existing Rushin attribution no longer
meets the threshold. See [coverage and all confidence counts](research_coverage.md).

Repeat import, SQLite integrity and foreign keys, and the automated
**200**-profile audit passed. The exact release checks are in the
[Batch 1403 release audit](release_batch_1403.md).

Replay on a private copy of the Batch 1402 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box667-closeout_batch-1403_2026-12-05.json
```

Next: **Box 668**, p. 404 rows **23–24** and **26–46**, **23** filings
visually checked against the original. The `Marine` note belongs to
row **24**, John S. Russell, not the adjacent John A. Russell in Box 667.
