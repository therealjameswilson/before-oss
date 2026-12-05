# Batch 1349: Box 613 documentary review

**December 5, 2026.** Reviewed all **15** filings at location
230/86/38/06: [printed p. 374, rows 10–24](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=374).
Redacted page images confirmed the box boundary, printed grades and
names, and the literal fragments `Also 058` and `Also 365`. The notes
are not expanded. No Box 613 personnel jacket was opened.

- **George J. Porto.** The matching Army card dates enlistment to
  **February 3, 1941**, before OSS existed. The civilian field covers
  paymasters, payroll clerks and timekeepers. No specific job, workplace,
  or individual transfer date follows from the card. Joseph A. Porto
  remains a separate unresolved filing.
- **Georgios P. Portolos and William (Bill) Portolos.** The
  [declassified roster, scan image 16](https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf#page=16)
  agrees with each of their distinct, privately checked index
  references. Their Army cards give the same October 1942 entry date
  but different civilian categories: cooks outside private households
  for Georgios, hotel and restaurant management for William. The Army
  transcription fuses Georgios’s surname and given name and adds an
  unexplained initial for Bill. Neither card identifies an employer.
- **William’s 87th Mountain Infantry sequence.** A
  [dated roster](https://www.anamniseis.net/dodekanisioi-sto-elliniko-tagma-tis-amerikis-kai-sto-office-of-strategic-services/)
  places Bill with an OSS group in July 1944. The
  [regimental history](https://10thmtndivdesc.org/wp-content/uploads/2024/01/87thhistory.pdf#page=102)
  places him with Company C in Italy in April 1945, consistent with the
  undated Denver roster. The dated Company C evidence is later than the
  documented OSS posting. It does not rule out an earlier term with
  Company C, but no such term was established. The original affiliation
  and its citations were revised in place and withheld from the
  pre-OSS projection, not deleted.
- **Other Army categories.** Paul R. Porter’s reserve card records
  carpentry, Floyd C. Portner’s card records cooking outside private
  households, George A. Portoulas’s card records waiting outside private
  households, and Alexander C. Poryzees’s reserve card records sales
  clerks. The [Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172)
  establishes occupational groups, not job titles, workplaces,
  individual OSS dates or reserve activation.
- **Unresolved identities.** The [North Dakota military roster](https://www.veterans.nd.gov/sites/www/files/documents/resource/P.pdf#page=54)
  provides a plausible same-name James A. Poseley, but no second
  identifier links the roster's Army entry to this OSS filing. Lee
  Porter and Monan M. Posey remain in conflict; their differently
  named Army cards were not used to add roles.

Added **14** cited claims (**1 high**, **13 qualified medium**) and
revised **1** existing claim. The bundle includes **45** claim-to-source
links. Batch dispositions: **7** temporal reviews, **5** archival reviews,
**2** retained conflicts, and **1** identity review. The batch adds **1**
verified affiliation profile and no newly verified employer profile.
The database now contains **15,008** citations to **8,826** documents.

All **23,978** source rows are linked to **23,932** profiles with
documented source inspections and archival assessments. **801 (3.3470%)**
have verified employment or self-employment; **2,073 (8.6620%)** have a
verified affiliation; **12,171** remain in requires-archival-review
status. Documented inspection does not imply every history is complete.

SQLite integrity, foreign keys, repeat import, unchanged frozen fields
and row-to-person mappings, targeted public projections and all seven
checks in the [200-profile audit](profile_audit.md) passed. **1,190**
Python tests passed in the checkout; the one private-database test
passed separately against the new checkpoint. The
[public snapshot](release_batch_1341.md) was not rebuilt or redeployed.

Resume from the private `batch1349-box613-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 612 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box613-closeout_batch-1349_2026-12-05.json
```

Next: **Box 614**, **24** filings at the same location, printed
p. 374 rows 25–35 and 37–46, and p. 375 rows 1–3. Compare the
two Edward G. Posniak filings without deduplicating the printed rows.
Check Leendert Pot’s existing employer claim before extending it.
