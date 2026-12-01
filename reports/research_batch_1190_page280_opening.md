# Batch 1190: page 280 opening checkpoint (working data)

The [printed page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=280)
has **46 original rows** and **46 distinct profiles**. Their printed names
were checked against the rendered page. This checkpoint adds **12 first
reviews** and **5 cited claims** (**3 high**, **2 qualified medium**).
**33** page profiles still await first review. The existing Shaw
Livermore Jr. archival disposition was not changed.

- A [1944 interview](https://www.newyorker.com/magazine/1944/02/12/livingston)
  dates **Goodhue Livingston Jr.'s** secretaryship at New York City's
  Board of Health to 1937–42 and directly names an earlier associate
  editor job with Pathé. The [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1987-pt6/pdf/GPO-CRECB-1987-pt6-2.pdf#page=110)
  separately places the municipal appointment before his 1942 OSS
  entry. The signed transfer date and the exact Pathé division remain
  unverified. The elder Goodhue Livingston's architectural practice and
  the younger Livingston's later executive secretary role are excluded.
- Eleven exact-field Army hits were assessed: **3 accepted**, **7
  plausible but held**, **1 rejected**. **Lee W. Liukko** and **Zebie
  J. Lockhart** have qualified occupational categories; **Alexander
  S. Lockwood** has a February 1942 salesperson category. No named
  company or immediate affiliation was inferred from a code. The
  seven short-field comparisons did not provide evidence adopted here.
- The two original **Narcizus J. Litwinas / Marcizus J. Litivinos**
  cross-page filings and **Stacey Lloyd / Kwong W. Lo** same-page
  filings retain distinct profiles. Exact-field hits do not authorize
  occupations to transfer between them. The literal names, suffixes and
  common-name alternatives remain distinct for the Carl B. Livingston,
  Donald J. Lobsinger, Julius Lobuono and Charles A. Locke reviews.
  Jack E. Lockard's Army candidate is materially incomplete.

The working database has **23,978/23,978** original rows linked,
**23,476/23,933 (98.0905%)** profiles with a recorded first review,
**733 (3.0627%)** with a verified named employer, **1,783 (7.45%)**
with a verified affiliation, and **22,236 (92.9094%)** assessed for
archival follow-up. **457** await first review. Claims: **2,112
confirmed**, **6,850 high**, **4,548 medium**, **535 low**, **513
conflicting**, and **5 unresolved**; **12,031** citations across
**7,299** distinct evidence documents. SQLite integrity and foreign
keys passed. No physical dossier was reviewed. The
[live release](release_batch_1189_page279.md) is still through page 279.

## Resume

Use private `research/backups/batch1190-page280-opening.sqlite`, or
replay on a copy of the page 279 release checkpoint with the saved
Army candidates:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page280-livingston_batch-1190_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page280-army_batch-1190_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1190_page280_army.csv
```

Continue the remaining page 280 documentary reviews without treating
this first recorded review as resolution of all identity or temporal cases.
