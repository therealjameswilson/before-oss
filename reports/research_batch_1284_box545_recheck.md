# Batch 1284: Box 545 language training, Army entry and occupations

All **32** Box 545 negative dispositions with one nonplanned log
were rechecked. Nine now have qualified civilian categories, nine
need identity review, and fourteen require original-file work.
Several of those dispositions also carry dated military evidence.
No named civilian employer, new jacket inspection, or entity merge
was added.

## Dated military evidence without an inferred transfer

**Wallace Sada Mukai.** The [Military Intelligence Service Language School registry](https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=90)
supplies the full middle name and independently matches the protected
reference in the index and Army file. The roster places him in the
December 1942 class listing at Camp Savage, Minnesota; the
[institutional history](https://encyclopedia.densho.org/wiki/Military_Intelligence_Service_Language_School/)
provides site context. The roster does not establish the exact
attendance, graduation or OSS-transfer date. His November 1942
Army entry also gives a broad civilian laboratory category, not a
named laboratory or research employer.

**Gust Mukanos.** The matching [Army extract](https://catalog.archives.gov/id/1263923)
dates his entry to **February 24, 1943**. The
[war memorial biography](https://www.uswarmemorials.org/html/people_details.php?PeopleID=24763)
gives **February 23** and identifies later OSS service. The public
affiliation uses February 1943 and retains both day readings. No
preceding unit, individual OSS entry date or occupation is supplied
by combining those two sources.

## Nine civilian categories

Ten numeric fields and one letter-prefixed field matched the indexed
names against the pinned **9,200,232-record** extract without shared
references. Elinor L. Muenster's letter prefix was present in the
source; only the delimiter convention differs across the two files.
The occupational groups were checked against the rendered Army
manual.

| Person | Army recording date | Category |
| --- | --- | --- |
| Elinor L. Muenster | March 10, 1943 | [Secondary-school teacher or principal](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Armando J. Muglia | June 4, 1941 | Laboratory technician or assistant |
| Wallace S. Mukai | November 12, 1942 | Laboratory technician or assistant |
| William L. Mulcahy | July 12, 1944 | [Police officer or detective, public service](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172) |
| Cornelius A. Mulder | February 10, 1943 | [Railroad brakeman](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| George E. Mullaney | September 23, 1942 | Shipping or receiving clerk |
| Patrick A. Mullen | February 23, 1942 | Messenger, errand worker or office assistant |
| Bennie Mullins | September 19, 1940 | Chauffeur or bus, taxi, truck or tractor driver |
| Joseph E. Mulroy | October 16, 1940 | Shipping or receiving clerk |

The cards for Muglia, Mullins and Mulroy predate both COI and OSS.
Mullen's predates formal OSS creation but not COI. The other card
dates do not establish where the civilian work falls in the person's
career. None identifies a workplace. The cards for Mukanos (code
993) and John L. Mulford (070) were matched but their codes are left
uninterpreted; neither code was turned into a job or unemployment.

## Officer and filing routes

Edward E. Muhs, Joseph J. Mulhern and Irving L. Mullen still require
an enlisted-to-officer or commission bridge. The same-name
[1946 Congressional Record](https://www.congress.gov/79/crecb/1946/06/27/GPO-CRECB-1946-pt6-12-1.pdf#page=109)
entry for Eugene G. Mulling, Junior, is a postwar identity lead.
The [Army history](https://mail.arsof-history.org/articles/v3n2_det_404_page_1.html)
identifies Captain Van Mumma in OSS in August 1945, but his
predecessor unit and civilian work remain unknown. A same-surname
business or public figure is not assigned to the unbridged Walther
Mumm or Robert Muller filings.

Request Entry A1-224, Box 545,
[page 333](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=333)
or [page 334](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=334).
Use location **230/86/37/02** for Francis J. Mulcahy and Dorothy
Mulloly and **230/86/37/03** for the other 30 selected rows.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 789 |
| Verified affiliation | 1,970 |
| Requires archival review | 12,382 |
| Negative-protocol dispositions | 852 |
| Negative dispositions with one nonplanned log | 486 |
| Known commissioned within the one-log group | 59 |

Apply to a writable Batch 1283 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box545-recheck_batch-1284_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Repeat imports added **32** unique attempt logs and **11** evidence
claims (two high and nine qualified medium). The high-confidence
military claims are excluded from the default count because the
individual sequence relative to OSS remains uncertain. All **918**
Python tests, SQLite integrity, foreign keys and the check of **20**
populated protected fields passed. Printed data, row memberships,
and canonical organization details were not changed. The
[coverage report](research_coverage.json) contains exact claim
and status totals. Next: Box 546, page 334, row 20 for all personnel
or row 23 for the commissioned selection. The site was not redeployed.
