# Batch 1296: Box 560 and Peter G. Nickles's music and Signal Corps history

Rechecked **18** negative dispositions with one nonplanned log:
eleven now explicitly require archival review, three need identity
review, three have occupation-only results, and one needs temporal
review to identify the exact immediate predecessor. No new employer
was verified.

## Peter G. Nickles: union, civilian music and Signal Corps

- The [October 1933 International Musician](https://www.worldradiohistory.com/Archive-All-Music/International-Musician/30s/International-Musician-1933-10.pdf#page=4)
  lists Peter G. Nickles among the transfers issued by Philadelphia
  **AFM Local 77**. An independently dated
  [1940 reader letter](https://www.worldradiohistory.com/Archive-Radio-Craft/1940s/Radio-Craft-1940-06.pdf#page=5)
  places the same unusual initialized name in Philadelphia. The
  transfer listing identifies the local, not a destination, venue
  or employer. The radio letter is not employment evidence.
- The [wartime OSS interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=56),
  printed page 53, interview XLVIII, records his earlier civilian
  work as a **violinist and orchestra leader**. The matching
  [Army card](https://catalog.archives.gov/id/1263923) records a
  civilian music category. The orchestra name, booking history,
  pay and whether it was his last civilian job are not established.
- He reports entering the **Army Signal Corps** in September 1942,
  going to Fort Monmouth for radio work, and joining OSS in
  September 1943. The Army card dates enlistment to September 2,
  1942. The [Army's Signal Corps history](https://history.army.mil/portals/143/Images/Publications/catalog/30-17.pdf#page=278)
  confirms the installation's training role, not his specific
  attendance dates. The interview does not establish what posting
  immediately preceded the transfer.

The Army and interview protected references agree with Peter's
index row. The interview heading gives technician fifth grade;
the [printed index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=342)
gives **T-4**. Both grades are retained as source statements.
The evidence comes from the interview's readable indexed text;
a direct download returned HTTP 403. No original
personnel jacket was reviewed.

## Other results

| Indexed name | Army card date | Civilian category |
| --- | --- | --- |
| Nick J. Nickolas | April 9, 1943 | Student, school unnamed |
| Meredith Z. Nicodemus | July 13, 1942 | Salesperson, employer unnamed |
| Milton H. Nielsen | June 7, 1943 | Student, school unnamed |

The [Army code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
supports these qualified readings. None of the three cards
establishes timing relative to the person's first OSS assignment.
Warren Nichols's matching card, dated November 14, 1945, is
later than the [October 1 dissolution of OSS](https://www.archives.gov/research/guide-fed-records/groups/226.html)
and is not used to place any pre-OSS work or assignment.

The earlier OSS identification of **Lt. Harry G. Nickles, USNR**,
is retained, but it documents wartime OSS service. The
[July 1944 Naval Reserve register](https://archive.org/details/registerofcommis144unit)
OCR did not establish an earlier appointment. R. M. Nicholson's
initials were not expanded. Henry M. Nielsen's seven-digit
printed field remains unchanged; the padded comparison had no
match. Nick J. Nickolas is filed in **Box 560, 230/86/37/04**;
the other 17 checked filings give **230/86/37/05**.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented research attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,989 (8.3107%) |
| Requires archival review | 12,465 |
| Negative-protocol dispositions | 632 |
| Negative dispositions with one nonplanned log | 266 |
| Known commissioned within the one-log group | 27 |

Documented source inspection is not proof that every protocol
step was completed. The [coverage report](research_coverage.json)
gives all confidence and status counts. The next one-log
all-personnel filing is Box 561, page 343, row 5. The first
known commissioned filing in that queue is Box 562, page 343,
row 37.

Apply to a writable Batch 1295 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box560-recheck_batch-1296_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **18** additional unique review logs, **six**
claims (two confirmed, one high, three medium) and **23**
claim-to-source links. All **three** batch-specific tests passed;
SQLite integrity, foreign keys, original row fields and source
links passed as well. The last suite run executed **954 tests**
with **36 setup errors** (SQLite disk I/O and out-of-space errors
while creating temporary databases or directories). A clean
full-suite run is pending disk space. The public site was not redeployed.
