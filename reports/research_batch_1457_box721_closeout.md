# Batch 1457: Box 721 documentary review

Reviewed all **33** filings on [printed p. 432, rows
45–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=432)
and [p. 433, rows 1–25 and 27–32](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=433).
No original indexed field or source-row membership changed.
The second Edith B Smith, on p. 433 row 26, is in **Box
722** and has not been updated in this batch.

## Findings

- **Bradish J Smith:** The [Army register](https://www.archives.gov/files/foia/pdf/nprc-crg-part5-508.pdf#page=40)
  agrees on his name and unique protected officer field. It
  records West Point cadet entry in July 1937, a 1941 B.S.,
  and commissioning in the Infantry on June 11, 1941. The
  [congressional nominations](https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt5/pdf/GPO-CRECB-1941-pt5-3-1.pdf#page=35)
  expand his name, the [West Point annual report](https://usmalibrary.contentdm.oclc.org/digital/api/collection/aogreunion/id/22534/download#page=44)
  corroborates his class, and the [obituary](https://www.washingtonpost.com/archive/local/1999/11/29/obituaries/c3929836-faa5-4a58-be1d-1ec5c67a3c62/)
  links him to OSS. The education and commission precede
  formal OSS. His first posting and immediate predecessor
  remain unverified, and his printed OSS rank field still
  appears blank.
- **Edward R and Edward G Smith:** The row-30 foreman
  attribution is withdrawn from the public profile. It
  depended on a padded comparison with a common name and
  no second corroborating detail. All three Edward R
  Smith jackets and person IDs remain separate. Edward G's
  incompatible Army hit is not assigned to him and does
  not establish a pre-OSS job.
- **Army cards:** Four exact-name reserve events and two
  exact-name wartime Army intake dates are documented
  separately. Clarence E Smith's civilian code is a broad
  printing-and-publishing group, not proof of a particular
  press or shop. Daniel T Smith's January 1946 event is
  not pre-OSS. Claude W Smith's padded match remains a
  private lead, not an attributed occupation.
- **Candidates kept separate:** The broadcast trade press
  documents a Carleton Smith at NBC, but no evidence links
  him to the indexed jacket. Mahlon Brewster Smith's college
  and Army research records do not settle the reversed
  forename and initial in the Brewster M Smith filing.

The cross-check covered **9** exact and **5** padded
comparisons: **9** name agreements, **1** incompatible name,
and **4** misses. The literal-name probe returned bounded hits
for **12** filings and saturated for **9** others. Those
literal hits were not treated as independent matches.

## Database audit and replay

Added **33** documented attempts, **8** affiliations and
**9** claims (**3** confirmed and **6** high), plus **18**
citations and **8** distinct source documents. Box 721's
dispositions are **18** identity reviews, **8** primary archival
reviews and **7** occupation or affiliation findings. The
200-profile audit, integrity checks and foreign keys passed.
The bundle reproduced the material contents of nine audited
tables on a fresh copy of Batch 1456. A repeated import did
not duplicate records.

All **23,978** source rows are linked. Each of the **23,930**
active profiles has a logged attempt, source inspection and
archival assessment. The database holds **45,616** attempts,
**17,429** citations and **9,959** distinct source documents.
**827** people (**3.4559%**) have a verified named employer;
**2,259** (**9.44%**) have a verified affiliation. **10,926**
are in the primary archival-review queue. These are coverage
measures, not proof that all pre-OSS histories are finished.

## Staged website

The production build contains **26,325** routes plus 404.
No routes changed from Batch 1456. All **23,930** profiles
match the **26** public shards; all **11** former profile
URLs resolve. Internal links passed across **26,326** HTML
files. **56,030** external URLs were inventoried, not all
requested. Type checks, **1,658** Python tests and **96**
browser checks passed, including **30** accessibility checks
across phone, tablet and desktop.
All **67** manifest assets match (**209,253,753** bytes).
The independent privacy audit found **0** unexpected
identifier matches across **26,398** public artifacts.
Staged manifest SHA-256:
`355388a7c2fc527b25030772e2b350b7fce0fd3542e0ccc5545ca9f67ecf36f0`.

Replay on a private copy of Batch 1456:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box721-closeout_batch-1457_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

The generator checks the official Army archive hash and
compares the protected officer field locally against PDF
image 40 of the official Army register, without emitting it.
This batch remains staged; [Batch 1452](release_batch_1452.md)
is still public. Next: [Box 722](../research/box722-opening_2026-12-06.md),
**27** filings.
