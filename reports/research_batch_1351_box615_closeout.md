# Batch 1351: Box 615 documentary review

**December 5, 2026.** Reviewed all **35** filings at location
230/86/38/06: [printed p. 374, row 36](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=374)
and [p. 375, rows 4–37](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=375).
Redacted crops checked the printed names and grades and retained
`Extract fr`, `Also in B`, `Also Ra`, `Also Prit`, and `Also Elw`
without expanding the text. No original Box 615 personnel jacket was opened.

- **Jens-Anton Poulsson.** [Store norske leksikon](https://snl.no/Jens-Anton_Poulsson)
  documents his *examen artium* before officer training in **1939**. The
  [Norwegian Industrial Workers Museum](https://www.nia.no/en/the-saboteurs/)
  and the encyclopedia place him on campaign in **Østfold in April
  1940**. The museum describes his officer training as just completed,
  while the encyclopedia describes him as still an officer candidate
  at the invasion. The completion date remains open. The existing
  Norwegian Independent Company 1 affiliation now specifies
  **November 1941**. These are Norwegian and Allied service records;
  neither source dates his individual OSS connection.
- **David C. Poulton and Vincent V. Poveromo.** Their exact Army cards
  document entry on **April 3, 1941** and **April 20, 1942** respectively,
  both before OSS existed. The Army civilian codes place them in broad
  driving and domestic-service occupational groups, respectively,
  without naming employers.
- **Davis B. Powell.** Only the T/Sgt filing matches the July 1942
  Enlisted Reserve Corps card. Its civilian field covers semiskilled
  bakery production, not a named bakery, and the reserve date does not
  demonstrate activation. The CAF-9 filing remains a separate
  unresolved entry. Both Stanley Potochnik filings also remain separate.
- **Philip B. K. Potter, Theodore J. Poulakos, Arris Poulos, and
  Sam C. Poulos.** Potter's December 1942 reserve card records student
  status without naming a school. The [award-catalog transcription](https://bid.candtauctions.co.uk/lot-details/index/catalog/184/lot/60054/Rare-and-Historically-Important-WW2-Special-Forces-Special-Allied-Airborne-Reconnaissance-Force-Operation-Violet-Military-Medal-)
  agrees with his protected field and confirms the initials as
  additional context. Redacted images of the [Greek OSS roster](https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf)
  rechecked the names and grades for Poulakos and both Poulos entries
  (images 14 and 16). The Army codes for them do not name a workplace.
  The Denver roster does not date Arris's 87th Infantry posting
  relative to OSS, so no preceding regiment is asserted.
- **Temporal and identity exclusions.** Louis G. Powell's matching
  August 1946 Army card postdates OSS dissolution. It adds no pre-OSS
  entry or employment claim. John Powell's name conflict remains
  unresolved. Joti Povnsobhon's printed spelling is unchanged;
  `Povnashon` is a web transcription, not a verified alias. The
  Free Thai context did not establish a match or a personal affiliation.

Added **26** cited claims (**3 high**, **23 qualified medium**) and
revised **2** existing Poulsson claims in place. The bundle includes
**71** claim-to-source links. Batch dispositions: **22** archival
reviews, **12** temporal reviews and **1** retained conflict. The batch
adds **2** verified affiliation profiles and no newly verified
employer profile. The database holds **15,044** citations to **8,839**
distinct documents.

All **23,978** source rows remain linked to **23,932** profiles with
documented source inspections and archival assessments. **801 (3.3470%)**
have verified employment or self-employment; **2,076 (8.6746%)** have a
verified affiliation; **12,151** are still in requires-archival-review
status. Documented source inspection does not mean every history is
complete.

SQLite integrity, foreign keys, repeat import, frozen index fields,
unchanged row-to-person mappings, targeted public projections and all
seven checks in the [200-profile audit](profile_audit.md) passed.
**1,200** Python tests passed in the checkout; the one private-database
test passed separately. The 11 files passed the protected-reference scan.
The [public snapshot](release_batch_1341.md) was not rebuilt or redeployed.

Resume from the private `batch1351-box615-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 614 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box615-closeout_batch-1351_2026-12-05.json
```

Next: **Box 616**, **17** filings at the same location, printed
p. 375 rows 38–46 and p. 376 rows 1–8. Recheck the existing evidence
for Eugene B. Power and Nelson P. Poynter and preserve separate Walter
Powers filings.
