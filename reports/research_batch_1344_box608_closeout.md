# Batch 1344: Box 608 documentary review

**December 5, 2026.** Reviewed all **28** filings at location 230/86/38/05:
[printed p. 370, rows 45–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=370)
and [printed p. 371, rows 1–26](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=371).
Redacted page crops confirm the box boundaries, printed names and grades,
and the literal notes **One fold** and **Also 055**. No original Box 608
personnel jacket was opened.

- **Frederick Rhodes Pleasants:** [Harvard’s Peabody Museum](https://peabody.harvard.edu/reconstructing-objects-story)
  documents employment at the **Buffalo Museum of Science** in 1938 and
  Harvard graduate study. The Buffalo position title and full dates are
  unverified. It is an earlier job, not the immediate predecessor to OSS.
  The existing 1940–42 Peabody assistantship remains a distinct affiliation.
  The [Peabody provenance study](https://peabody.harvard.edu/reconstructing-objects-story)
  also points to his 1946 federal employment application in RG 239,
  `Personnel—Available, Peck Through Von Moltke, 1945–1946`, as a direct
  follow-up for the incomplete job titles and dates.
- **James Sachs Plaut:** His [February 1941 letter](https://s3.amazonaws.com/archives.phillipscollection.org/pdf/IRD_1640_a.pdf#page=6)
  names him director of the **Institute of Modern Art, Boston**.
  [ICA Boston’s institutional chronology](https://www.icaboston.org/about/history/)
  documents the broader 1939–42 period and acting directors during his
  wartime absence. [NARA’s history of the wartime unit](https://www.archives.gov/research/holocaust/art/oss-art-looting-investigation-unit-reports.html)
  documents his service in the **Office of Naval Intelligence** from 1942
  and his selection from that office for OSS work. November 21, 1944 is
  the unit’s authorization date, not his individual transfer or end of
  naval service; the profile no longer uses it as an assignment end date.
- **Gerard A. Plante:** The matching Army card documents March 1942
  enlistment, before OSS was established, and a general-clerk category.
  It does not give the first unit or a civilian employer. The Army
  comparison includes five exact-field name agreements and one qualified
  zero-padded candidate. Alfred D. Plamondon’s card records a reserve
  entry and a student code, not activation or a school. The similarly
  named industrialist remains unlinked. William G. Plaetti and Karl J.
  Platz retain their conflicts; neither receives the disputed card’s
  occupation or service date.
- **Robert S. Platt:** The [Library of Congress annual report](https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf#page=37)
  clearly identifies a Robert Swanton Platt, geography professor at
  the University of Chicago and 1944 Library of Congress maps appointee.
  The sentence about OSS service refers to **Colonel Martin**, not
  Platt. The geographer’s employers remain an identity lead and are
  not attributed to the unnumbered index filing.

Added **15** cited claims (**3 high**, **12 qualified medium**) and
updated **3** existing claims without duplicating their affiliations.
The evidence bundle contains **39** claim-to-source links and **28**
documented research outcomes. Batch dispositions: **2** retained
verified-employer outcomes, **2** retained conflicts, **5** identity
reviews, **5** temporal reviews, and **14** archival reviews.
The working database contains **14,913** citations to **8,791** distinct
documents.

All **23,978** source rows are still linked to **23,932** active profiles
with documented source inspections and archival assessments. This is not
complete pre-OSS research. **800 (3.3428%)** have verified employment or
self-employment, **2,059 (8.6035%)** have a verified affiliation, and
**12,231** remain in requires-archival-review status. The named Buffalo
appointment adds an employer to an already verified profile, so it does
not increase the *number of people* with verified employers.

SQLite integrity, foreign keys, repeat import, frozen source data and
row-to-person mappings, public claim projection, and the
[200-profile audit](profile_audit.md) passed. **1,165** Python tests
passed in the checkout and the one database-dependent test passed
separately against the private checkpoint. All **11** files in this
update passed a protected-reference scan. The
[public snapshot](release_batch_1341.md) is unchanged.

Resume from the private `batch1344-box608-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 607 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box608-closeout_batch-1344_2026-12-05.json
```

Next: **Box 609**, **33** filings at the same location, in p. 371 rows
27–46 except row 36 (Box 625), and p. 372 rows 1–15 except row 14
(Box 610). Follow the [Western University faculty records](https://www.uwo.ca/univsec/pdf/senate/minutes/2008/m0802sen.pdf#page=2)
for the Edward G. Pleva candidate; match the person and wartime sequence
before assigning academic employment to the index filing.
