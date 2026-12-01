# Batch 1275: Howard M. Chapin's employers and ten page-77 reviews

Two prewar employers are documented for **Howard M. Chapin** (printed
page 76, row 46). This follows up a namesake exclusion in Batch 1274.
All **ten** page-77 negative dispositions with a single nonplanned log
also received a second source inspection: five need identity review
and five need original-file review. No page-77 profile gained a claim
and no person was merged.

## Howard M. Chapin: last civilian employer and earlier work

The [January 1946 Dartmouth class notes](https://archive.dartmouthalumnimagazine.com/article/1946/1/1/1928)
reproduce the Legion of Merit citation naming **Howard M. Chapin**,
lieutenant colonel, Army of the United States, 2677th Regiment, OSS.
The notes also report his planned return to General Foods. The
[August 1943 Dartmouth War Directory](https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory)
lists him as an Army captain. National Archives [Entry 214](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html),
Box 3, WN 24501, lists a letter to Howard Chapin dated August 9, 1944.
That finding aid is not a review of the letter or his personnel jacket.
The Rhode Island librarian Howard **Millar** Chapin died in 1940 and
is not the OSS officer.

- **General Foods Corporation**, last documented civilian employer
  before wartime service. A [1948 trade profile](https://www.worldradiohistory.com/Archive-Sponsor-Magazine/1948/Sponsor-1948-05-1.pdf#page=14)
  dates his start to 1929. [February 1932](https://archive.dartmouthalumnimagazine.com/article/1932/2/1/class-of-1928)
  and [October 1939](https://archive.dartmouthalumnimagazine.com/article/1939/10/1/1928)
  class notes document the New York advertising work and his 1939
  appointment to manage advertising for the cereal group.
- **Silver, Burdett & Co.**, earlier civilian employer. Dartmouth's
  [1953 obituary](https://archive.dartmouthalumnimagazine.com/article/1953/11/1/deaths)
  specifies assistant to the advertising manager before he joined
  General Foods. The exact start and end dates are unknown. The
  obituary's web transcription renders the forename inconsistently
  in its heading and caption; the caption, class year, General Foods
  career, OSS award, rank, and wartime assignment identify the same
  Howard Mulford Chapin.

Both employment claims are high confidence. The sources support his
Army commissioning status without changing the index's blank rank cell.
They do not establish his first Army posting, the date he left civilian
work, or a direct transfer from General Foods into OSS. Request the
original **Box 117** jacket and service chronology.

## Page 77 original-file routing

RG 226, Entry A1-224, [printed page 77](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=77),
archival location **230/86/28/05** for all ten records. Both printed name
forms and the Jr. suffix for Dwight W. Chapman were visually checked.

| Box | Page-77 rows | What to check |
| --- | --- | --- |
| 117 | 2 | Pull the James Chapin jacket separately from adjacent James P. Chapin. [Entry 210, WN 14241](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=127) uses James P. for the Congo officer. It does not link the uninitialed row to the museum career. Keep both rows and their possible-duplicate group. |
| 118 | 3–5, 7–8, 10–11, 15–16 | Verify signed names, employments and postings. The [Harvard thesis guide](https://hollisarchives.lib.harvard.edu/download_collection_pdf/hua27024.pdf#page=11) lacks a Jr. for Dwight Westley Chapman. The [Cleveland city directory](https://cplorg.contentdm.oclc.org/digital/api/collection/p16014coll29/id/59058/download#page=1) gives a law-firm lead for a Horace L. Chapman, not an identity match or a pre-OSS date. |

The pinned Army file's **9,200,232** records yielded no match for the
one exact eight-digit field and the one leading-zero-only comparison.
Literal Army name-band counts are discovery leads, not identified people.
A separate research question and source comparison is saved for each row.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented first inspection | 23,933 / 23,933 |
| Active profiles with archival assessment | 23,933 / 23,933 |
| Active profiles with logged original file review | 8 |
| Verified employment or self-employment | 784 |
| Verified affiliation | 1,960 |
| Requires archival review | 12,326 |
| Negative-protocol dispositions | 1,012 |
| Negative dispositions with one nonplanned log | 646 |
| Known commissioned within that one-log group | 90 |

Apply to a writable Batch 1274 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-chapin-chapman-recheck_batch-1275_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

See the [full coverage report](research_coverage.json) for status and
claim counts. An archival assessment or initial online inspection is
not an original-file review or a completed research protocol.
The next flagged all-personnel case is on page 322, Box 527, row 32.
The commissioned selection starts in the same box, row 36.

Replaying the bundle left **11** unique new attempt logs and **two**
high-confidence claims, with no change to printed values or link
membership. SQLite integrity and foreign-key checks passed. None of
the three populated protected values appeared in the new artifacts.
All **888** Python tests passed. The public site was not rebuilt or
redeployed for this batch.
