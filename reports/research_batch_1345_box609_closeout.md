# Batch 1345: Box 609 documentary review

**December 5, 2026.** Reviewed all **33** filings at location 230/86/38/05:
[printed p. 371, rows 27–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=371),
except row 36 (Box 625), and
[printed p. 372, rows 1–15](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=372),
except row 14 (Box 610). Redacted page crops confirm the exceptions,
printed spellings and grades, and notes **portion s** and **Extract fr**.
No original Box 609 personnel jacket was opened.

- **Four verified pre-OSS military dates.** The [official Army file](https://catalog.archives.gov/id/1263923)
  matches the names and protected fields of Ralph A. Plesko (September
  1941), Theadfield L. Poehl (April 1942), George W. Pohle (March 1942),
  and Cornelius Poillon (January 1941). Their dates precede the June
  1942 establishment of OSS. None supplies an immediate transfer or a
  named civilian employer. A [1942 county newspaper](https://texashistory.unt.edu/ark:/67531/metapth175526/m1/5/)
  corroborates the uncommon Poehl name but does not name the farm or
  warrant an inference of self-employment.
- **Richard F. Plunkett.** Both printed rows agree with the same name
  and protected Army reference. The existing person linkage remains,
  but the **M/Sgt** row in Box 625 and **T/Sgt** row in Box 609 remain
  separate source rows. The dated Army card and transportation category
  do not establish grade order, employer, or OSS transfer date.
- **Edward G. Pleva.** Western’s [Senate minutes](https://www.uwo.ca/univsec/pdf/senate/minutes/2008/m0802sen.pdf#page=2)
  and [university calendar](https://dasc.lib.uwo.ca/files/original/75ec06d9e5b3ca37b95e7f4c67f010f555c53cad.pdf#page=126)
  document geographer Edward Gustav Pleva’s 1938 arrival at the
  University of Western Ontario. Neither connects him to the
  unnumbered OSS filing, so no employer is attributed. Jessie Jean
  Poesch’s [1944 Antioch degree](https://www.americanantiquarian.org/annualreports/2011.pdf#page=40)
  likewise remains unlinked to the CAF-4 filing; her
  [postwar relief work](https://www.sah.org/wp-content/uploads/2025/08/2011-vol-55-no-3.pdf#page=12)
  is not a pre-OSS employer.
- **Harry B. Plowman and disputed cards.** Fort Worden’s
  [oral-history index](https://fortwordenoralhistoryprogram.org/wp-content/uploads/2012/01/comp-list-mil-dxtx-parks.pdf#page=71)
  records a same-name Army officer, but the 1954
  [Congressional Record reference](https://www.govinfo.gov/content/pkg/GPO-CRECB-1954-pt8/pdf/GPO-CRECB-1954-pt8-9.pdf#page=79)
  differs from the OSS filing. The wartime identity remains ambiguous.
  Henry P. Plourde, Andy N. Podolak, and Charles M. Poe retain their
  existing Army reference conflicts. No disputed card’s date or civilian
  occupation is assigned to those profiles.

The comparison yielded **14** identity-consistent Army records, including
four reserve entries. The [original occupation tables](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
were checked visually, including the adjacent electrical-manufacturing
categories. Peter G. Pocock’s student code does not name a school; John
J. Poklar’s electrical machinery and accessories manufacturing code does
not name a company. Reserve entry is not proof of activation.

Added **28** cited claims (**4 high**, **24 qualified medium**),
**70** claim-to-source links, and **33** review outcomes. Batch
dispositions: **14** temporal reviews, **12** archival reviews,
**4** identity reviews, and **3** retained conflicts. The working
database contains **14,939** citations to **8,801** distinct documents.

All **23,978** printed rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. This is not
complete pre-OSS research. **800 (3.3428%)** have verified employment or
self-employment, **2,063 (8.6203%)** have a verified affiliation, and
**12,213** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, frozen source data and
row-to-person mappings, targeted public claim checks, and the
[200-profile audit](profile_audit.md) passed. The checkout passed
**1,170** Python tests; the single database-dependent test passed
separately against the private checkpoint. All **11** files in this
update passed a protected-reference scan. The
[public snapshot](release_batch_1341.md) is unchanged.

Resume from the private `batch1345-box609-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 608 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box609-closeout_batch-1345_2026-12-05.json
```

Next: **Box 610**, **31** filings on printed p. 372, row 14 and
rows 16–45, at 230/86/38/06. The existing Dana Hall record for Magda
Pollaczek can be followed back to her earlier library work: the
[Bryn Mawr alumni interview](https://www.brynmawr.edu/bulletin/magda-tisza-43)
names that work during her studies. Verify its dates and employing unit
independently before marking any specific position or period.
