# Batch 1355: Box 619 documentary review

**December 5, 2026.** Reviewed **26** filings at location 230/86/38/07,
[printed p. 377, rows 4–28 and 33](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=377).
Redacted page renders verified the four intervening Box 620 lines, the
return to Box 619 for Ursula E. Price, and the literal notes `Extract fr`
and `Also Puc`. No original personnel jacket was opened or authenticated
Catalog API request made.

- **Ernest Batson Price.** The [archival career description](https://snaccooperative.org/vocab_administrator/resources/6356912)
  dates his U.S. consular service in China to 1914–1929; his
  [April 1928 dispatch](https://history.state.gov/historicaldocuments/frus1928v02/d209)
  directly documents him as consul at Tsinan. The archival description
  and [airline roster](https://www.cnac.org/operationspersonnel01.htm)
  identify him as president of China Airways in 1929; the exact end
  date is not established. A [catalogued dissertation](https://ci.nii.ac.jp/ncid/BB02783089)
  dates his Johns Hopkins doctoral work to 1933, not employment there.
  The [1937 campus paper](https://campub.lib.uchicago.edu/text/?docId=mvol-0004-1937-0514)
  and [January 1940 newspaper](https://library.usi.edu/record/1538822/files/4436.pdf%3B#page=4)
  extend the attested dates of his existing International House
  directorship beyond the previously cited 1938 record. These are
  dates of evidence, not the appointment and departure dates. His
  immediately preceding affiliation and last civilian employer remain open.
- **Analouise C. Price.** A [published obituary](https://www.legacy.com/us/obituaries/washingtonpost/name/analouise-bolten-obituary?id=37954383)
  connects the rare name, the wartime surname Price, and OSS service.
  It supports qualified earlier student attendance at Barnard
  College. It names no earlier employer, academic year, or immediate
  OSS transition.
- **Army evidence.** Exact protected matches date John C. Prevost's
  enlistment to **September 16, 1941** and Norman B. Price's to
  **April 20, 1942**, before OSS existed. Codebook categories support
  librarian and motor-vehicle repair occupations, not named workplaces.
  A promising draft registration lead for Prevost was inaccessible
  and not used to name a library. All eight other accepted Army dates
  postdate OSS formation and remain qualified. Joseph J. Previte's
  and Norman S. Price's November 1942 entries are reserve entries,
  not activation or transfer dates.
- **Conflict and name safeguards.** Roger Prevost's U.S. Army entry
  and the [National Park Service history](https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm)
  describing a Free French lieutenant at June 1942 training are not
  resolved into a single sequence.
  The agreeing and disagreeing Army cards for Francis B. Price remain
  a conflict. Elizabeth M. and Elizabeth W. Price remain separate,
  as do Norman B. and Norman S. Price. The out-of-sequence Ursula E.
  Price filing remains unresolved.

Added **24** claims (**5 high**, **19 qualified medium**) and
revised **1** earlier high-confidence claim in place, with **61**
claim-to-source links in the bundle. Batch dispositions: **12**
archival reviews, **10** temporal reviews, **2** retained conflicts,
**1** non-employment student result, and **1** documented earlier
employer retained. The working database gained **2** verified
affiliation profiles and no newly verified employer profile. It
contains **15,116** citations to **8,874** distinct documents.

All **23,978** printed rows map to **23,932** active profiles with
documented source inspections and archival assessments. **802 (3.3512%)**
have verified employment or self-employment; **2,083 (8.7038%)** have a
verified affiliation; **12,128** remain in requires-archival-review
status. The [coverage report](research_coverage.md) gives full
status and confidence counts.

SQLite integrity, foreign keys, frozen source fields, unchanged
row-to-person mappings, and repeat import passed. Public projection
checks confirmed that student links were not employers and the
unavailable draft card did not supply a public claim. The
[200-profile audit](profile_audit.md) passed all seven checks.
**1,220** Python tests passed in the checkout and the private-database
test passed separately. All 11 changed files passed the protected-number
scan. The [public snapshot](release_batch_1341.md) was not rebuilt
or redeployed.

Resume from the private `batch1355-box619-recheck.sqlite` checkpoint.
To reproduce it, use a private copy of the Box 618 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box619-closeout_batch-1355_2026-12-05.json
```

Next: **Box 620**, **18** filings at printed p. 377, rows 29–32 and
34–46, and p. 378, row 1.
