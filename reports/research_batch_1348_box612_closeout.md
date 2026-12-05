# Batch 1348: Box 612 documentary review

**December 5, 2026.** Reviewed all **33** filings at location
230/86/38/06: [printed p. 373, rows 23–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=373)
and [p. 374, rows 1–9](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=374).
Redacted crops confirmed the names, grades, boxes and the literal
notes `One fold`, `Also 032`, `Extract fr`, `Also 030`, and `Polish Ar`.
The notes remain unexpanded. No original Box 612 personnel jacket was opened.

- **Karl G. Porges.** The [Ludwig Boltzmann Gesellschaft research biography](https://mountaintroops.lbg.ac.at/bio/karl-g-porges/?lang=en)
  links the index's officer reference and grade to an earlier enlisted
  record. It explicitly dates his transfer from **Company K, 85th
  Mountain Infantry Regiment, at Camp Hale** to OSS in **February 1944**.
  The [Denver Public Library roster](https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=558)
  independently confirms Company K. The older probable claim was
  updated in place, not duplicated. Earlier evidence includes his
  September 1941 Army entry, basic training at Camp Roberts, and
  signal training in California and New Jersey. His linked 1941
  Army record gives an acting occupational group, not a named theater,
  contract or civilian employer. The archival memoir is cited by the
  research project as **AFC/2001/001/50310**; it was not directly examined.
- **Eva M. Popovich and Eli Popovich.** The [veterans association's original newsletter](https://www.veteransofthebattleofthebulge.org/vbob/wp-content/uploads/2011/03/1994-Aug.pdf#page=16)
  confirms that Eva was recruited while at university. Her existing
  claim now cites the publisher's issue directly; her school remains
  unnamed. The [Washington Post obituary](https://www.washingtonpost.com/archive/local/2000/02/02/deaths-elsewhere/48d6cb24-0fbe-4c28-88a9-cbd91ccf4418/)
  names Eli's wartime Army division without dating it relative to the OSS
  transfer. His qualified engineering history is retained.
  [Esquire](https://classic.esquire.com/article/1975/6/1/six-good-spies)
  describes ironwork as his occupation in 1975, not before OSS. The
  Chicago musical ensemble's Eli Popovich is not assigned to this profile.
- **Separate Army entry and occupational category.** Ten exact
  index-to-Army matches and the separate Porges bridge support **11**
  entry or reserve dates. Homer W. Popoff, William B. Popovich,
  Edmund S. Porada and Jack Porte entered before OSS existed. The
  [Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  describes William's metalworking and Edmund's aircraft-building
  categories without naming employers. Porte's broad art category
  does not establish a specific specialty. Frank H. Porter's June 15,
  1942 date is not before the founding of OSS; his individual transfer
  is still unverified. John Popa's reserve date is not activation or a
  documented posting.
- **Namesakes and conflicts.** Arthur A. Pope's shared reference
  remains a conflict. Armando Poretta's Army candidate has a substantive
  name difference; no date or occupation was attached. Edmund and Edward
  Porada remain separate. An [OSS interview index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=15)
  names Paul B. Pope at Vis but does not establish a protected-field
  bridge or earlier employment. The two Charles Pooler filings
  cannot be linked to an industry namesake by the trade notices alone.

Added **25** claims (**9 high**, **16 qualified medium**), upgraded **2**
existing Porges claims and strengthened the citations for **2** existing
Eva Popovich claims. The bundle includes **70** claim-to-source links
across all new and revised claims. Batch dispositions: **16** archival
reviews, **11** temporal reviews, **3** identity reviews, **1** retained
conflict, **1** occupation-only finding, and **1** completed military
sequence with the civilian question open. The full database now contains
**14,997** citations to **8,823** distinct documents.

All **23,978** source rows remain linked to **23,932** active profiles.
All have documented source inspections and archival assessments. This
does not mean each person's pre-OSS history is complete. **801 (3.3470%)**
have verified employment or self-employment, **2,072 (8.6579%)** have a
verified affiliation, and **12,179** are in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, frozen index fields,
unchanged row-to-person mappings, the targeted public projections, and
all seven checks in the [200-profile audit](profile_audit.md) passed.
**1,185** Python tests passed in the checkout; the one private
database-dependent test passed separately against the new checkpoint.
The 11 changed files passed the protected-reference scan. The
[public snapshot](release_batch_1341.md) was not rebuilt or deployed.

Resume from the private `batch1348-box612-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 611 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box612-closeout_batch-1348_2026-12-05.json
```

Next: **Box 613**, **15** filings at the same location, printed p. 374
rows 10–24. The Porter and Porto entries include unresolved name
matches; compare the two Portolos filings individually and verify the
existing 10th Mountain roster lead before extending any earlier timeline.
