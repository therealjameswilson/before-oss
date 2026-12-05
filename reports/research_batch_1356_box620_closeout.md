# Batch 1356: Box 620 documentary review

**December 5, 2026.** Reviewed **18** filings at 230/86/38/07:
[printed p. 377, rows 29–32 and 34–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=377),
and [p. 378, row 1](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=378).
Redacted PDF crops verified the out-of-sequence Box 619 row and the
literal notes `One fold`, `Also 335`, `Also in B`, `French`, and
`Also 016`. No original jacket was opened and no authenticated
Catalog API request was made.

- **Edgar Allen Prichard.** The [NPS history](https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm)
  quotes his recollection of going from Army company-clerk duty to a
  Special Operations posting under the Coordinator of Information
  in spring 1942. That was before OSS was established. The Army role
  remains documented, but is no longer flagged as immediately before
  OSS; no personal OSS transfer order has been located. The [CIA
  historical article](https://www.cia.gov/resources/csi/static/9fcce008aa5f6c6617523f9516c378e0/Studies54No2-Extracts.pdf#page=50)
  cites his Box 620 file. The [Fairfax history](https://www.historicfairfax.org/wp-content/uploads/2012/05/HFCI34-2005.pdf#page=5)
  and [obituary](https://www.washingtonpost.com/archive/local/2000/08/17/edgar-prichard-dies/665d25f9-3e06-4f2c-a13e-8c26b06b0ea9/)
  name earlier Tulsa and Oklahoma university attendance, without dates.
  His law degree was postwar. Neither a cover affiliation nor a later
  employer is used to fill the remaining Tulsa journalism gap.
- **Nancy Montague McCandlish Prichard.** A [1941 Smithsonian staff
  photograph](https://siarchives.si.edu/collections/siris_sic_8308)
  identifies N. M. McCandlish at the Astrophysical Observatory.
  This anchors the existing verified Observatory affiliation without
  assuming precise hire or departure dates. The
  [obituary](https://www.washingtonpost.com/archive/local/2006/10/07/nancy-prichard/bab7a6e5-cdf3-4621-b551-f380fa962f50/)
  dates her earlier Sweet Briar graduation to 1938. Her employer
  remains the Observatory, with the source-specific role wording
  preserved separately from the student record.
- **Charles E. Prieve.** The [Wisconsin Law alumni scan](https://repository.law.wisc.edu/s/uwlaw/item/305267)
  places him in the class of 1941, and the [later institutional
  honor roll](https://repository.law.wisc.edu/s/uwlaw/item/306175)
  gives the expanded name. The visual check confirmed which printed
  class heading applies. His 1945 Army card records the combined
  lawyers-and-judges category. Neither it nor the undated early
  clerkship lead establishes a named pre-OSS employer.
- **Army and identity boundaries.** Robert R. Price's exact Army
  card dates enlistment to **June 12, 1941**, before OSS existed.
  The four other accepted dates are qualified pending individual
  OSS chronology. The agreeing Wayne E. Price card and the
  discrepant Ellwood Pride card date to after OSS dissolution;
  neither supplies a pre-OSS date or employer. Raford C. Price's
  Army-name conflict remains unresolved. Vangjel Prifti's placement
  is not inferred from later same-name records.

Added **15** claims (**2 high**, **13 qualified medium**) and revised
**2** existing claims in place. The bundle contains **42**
claim-to-source links. Batch dispositions: **10** archival reviews,
**5** temporal reviews, **1** retained conflict, **1** occupation-only
result retained and **1** verified employer retained. The working
database gained **1** verified affiliation profile and no newly
verified employer profile. It holds **15,135** citations to **8,884**
distinct documents.

All **23,978** printed rows map to **23,932** active profiles with
documented source inspections and archival assessments. **802 (3.3512%)**
have verified employment or self-employment; **2,084 (8.7080%)**
have a verified affiliation. **12,123** remain in requires-archival-review
status. See the [coverage report](research_coverage.md) for the
complete confidence and status counts.

SQLite integrity, foreign keys, idempotent import, frozen printed fields,
stable row-to-person mappings, and targeted public projections passed.
One already-required person-level manual-review flag now also appears
on its source link; no previous flag was removed. The
[200-profile audit](profile_audit.md) passed all seven checks.
**1,225** Python tests passed in the checkout; the private-database
test passed separately. All 11 changed files passed the protected-number
scan. The [public release](release_batch_1341.md) was not rebuilt or
redeployed.

Resume from the private `batch1356-box620-recheck.sqlite` checkpoint.
To reproduce it, import the evidence into a private copy of the
Box 619 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box620-closeout_batch-1356_2026-12-05.json
```

Next: **Box 621**, **23** filings on printed p. 378, rows 2–24.
