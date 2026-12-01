# Batch 1199: page 151 Army review (working data)

Reviewed all **18 exact-field** Army candidates against the original
[OSS index, printed page 151](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=151),
the pinned **9,200,232**-record Army corpus, a literal-name census, the
separate enlistment and Reserve layouts, and the historical codebook
images. **11** matches supported recorded civilian categories, and
**7** were held as possible identities with no claim transferred.
Three padded-only leads are outside this review: Paul L Foreman,
William J Formeca, and Robert H Forsyth. They are not exact matches.

- Stephen R Ford's May 1941 Army card records a warehousing or
  materials-handling category. It predates OSS but names no employer.
- The ten wartime categories are qualified: the date belongs to the
  Army record, not to the actual job or to the start of OSS service.
  Bertram R Forer's September 1942 category was statistician. The
  [March 1948 Government Publications Monthly Catalog](https://www.govinfo.gov/content/pkg/GOVPUB-GP3-f37db32f99065bcd8748e2daa62bf227/pdf/GOVPUB-GP3-f37db32f99065bcd8748e2daa62bf227.pdf#page=30),
  entry 5329. It names him on a publication but does not date any
  earlier Civil Service Commission appointment.
- In the January 1944 case, the amended student code names no
  school and does not establish enrollment. No student category is
  assigned to the ambiguous November 1942 Reserve candidate.
- For John Thomas Foreman the initial and suffix in the Army
  transcription are not proof of the full printed given name. Neither
  Robert Forrest filing is merged with the other. Code 999 is left
  uninterpreted; it does not indicate unemployment.

Page 151: **46** original rows; **20** persons with saved attempts
(including the previously researched James R Forgan); **26** first
reviews still owed. National working database: **23,978/23,978**
originals linked across **23,933** active profiles; **23,840
(99.6114%)** with an attempt, **747 (3.1212%)** with a verified named
employer, **1,820 (7.6046%)** with a verified affiliation, and
**22,622 (94.5222%)** assessed for archival follow-up. These are not
completion rates. Of the **93** first reviews still owed, **26** are on
page 151, **44** on page 152 and **23** on page 444. **984** profiles
remain in progress; **11,915** are marked for archival review; **3,734**
need identity review; **258** need temporal review. There are **717**
possible duplicate clusters and **730** recorded conflicts.

Claim grades: **2,113 confirmed**, **6,920 high**, **4,612 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. There are
**12,277** citations and **7,484** unique source documents.

SQLite integrity, foreign keys, targeted cohort tests, and all
**828** Python tests passed. No page 151 build was deployed. The
[page 150 release](release_batch_1198_page150.md) is still the verified live
version. Resume from private
`research/backups/batch1199-page151-army.sqlite`, or replay the following in
order on a copy of the [Forsten checkpoint](research_batch_1199_page151_forsten.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page151-army_batch-1199_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1199_page151_army.csv
```

Next: review the 26 remaining originals on this page. Check named
wartime rosters against the rank and full name first; follow with
earlier institution, newspaper and employer records. Revisit the
Forer commission lead only if a dated appointment or equivalent
contemporaneous record turns up.
