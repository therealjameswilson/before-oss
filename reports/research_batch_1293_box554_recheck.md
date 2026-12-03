# Batch 1293: Box 554 Army records and corrected retrieval instructions

Rechecked **15** negative dispositions with one nonplanned log on
[printed index page 339](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=339).
Four now require original-file research, four need identity review,
two need temporal review and five have occupation-only results.

## Two dated earlier military affiliations

- **John W. Neilson** enlisted in the U.S. Army on June 6, 1941,
  before COI or OSS. The name and nonshared protected reference
  agree with the [official Army file](https://catalog.archives.gov/id/1263923).
  The [1939 Concordia minutes](https://cms4files1.revize.com/concordianew/1939.pdf#page=18)
  name a John W. Neilson but supply no wartime bridge; the zoning
  commission service is not attributed to the indexed sergeant.
- **Malcolm W. Neill** entered the Enlisted Reserve Corps on June
  10, 1942, three days before the [formal creation of OSS](https://www.archives.gov/research/military/ww2/oss/timeline).
  The [Army file](https://catalog.archives.gov/id/1263923) documents
  a reserve entry, not active-duty induction or a direct OSS transfer.
  The [May 1942 trade-paper page](https://www.worldradiohistory.com/Archive-BC/BC-1942/1942-05-11-BC.pdf#page=69)
  identifies a Canadian broadcaster named Malcolm Neill; the adjacent
  Army-entry notice is for Ralph Hatcher. Neither is evidence for an
  employer or Army entry for Malcolm W. Neill.

## Seven qualified civilian categories

| Indexed name | Recorded date and type | Army civilian category |
| --- | --- | --- |
| Nicholas Nefopulas | June 7, 1943, enlistment | Student, school unnamed |
| Bernard R. Nehring | August 28, 1942, reserve | Stock clerk |
| Leroy A. Neigh | April 5, 1943, enlistment | General office clerk |
| Malcolm W. Neill | June 10, 1942, reserve | Mechanic or repairer, not elsewhere classified |
| John W. Neilson | June 6, 1941, enlistment | Apprentice to other trades |
| Ben Neivert | September 18, 1942, reserve | Leather-products work, other than boots and shoes |
| Harold Nelchin | October 14, 1942, enlistment | Chauffeur or driver: bus, taxi, truck or tractor |

The [official code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
supports these readings; it does not name workplaces or a school.
Five cards postdate formal OSS creation and do not establish timing
relative to the individual's first OSS assignment. The two earlier
categories are not evidence of work dates or a named employer.

## Printed layout and archival routing

The 15 rechecks and the additional notes for **Stanley Nehmer**,
**Julian M. Neimczylc** and **Gerhardt Nellhaus** now refer to
**Box 554**, not the Box 553 named by an inherited instruction.
The three additional corrections did not change research status,
identity or attempt count. Printed location is **230/86/37/05**
except for **Jack F. Neller**, whose Box 554 row gives
**230/86/37/04**. The image puts Leonard Negre's **Lt** in the
middle-initial column and leaves the rank cell blank; both raw fields
and the existing normalization stay intact.

The [Army Register](https://archive.org/details/officialarmyregi1945unit)
did not substantiate the five checked commissioned filings. The three
seven-digit comparisons were padded for search only and returned no
match. Gabrielle Neiss's eight-digit field also had no match. A
non-hit does not rule out service, and no original jackets were reviewed.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a research attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,987 (8.3023%) |
| Requires archival review | 12,441 |
| Negative-protocol dispositions | 679 |
| Negative dispositions with one nonplanned log | 313 |
| Known commissioned within the one-log group | 34 |

Logging a source inspection does not certify full protocol completion.
The [coverage report](research_coverage.json) gives the full status
and confidence counts. The next one-log all-personnel filing is Box
558, page 341, row 23; the first known commissioned filing is row 27.

Apply to a writable Batch 1292 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box554-recheck_batch-1293_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **15** additional unique logs, **nine** claims
(two high, seven medium) and **34** claim-to-source links. All
**945** Python tests passed. SQLite integrity and foreign keys passed;
printed data, source-to-person memberships and original-file counts
were unchanged. The website was not rebuilt or redeployed.
