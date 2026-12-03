# Batch 1288: Box 549 military entries and civilian categories

Rechecked all **15** Box 549 profiles in the negative dispositions
with one nonplanned log. Nine now need identity review, three
require original-file research, two need individual chronology
review, and one has qualified occupation evidence only. No named
employer or new original personnel-file examination was added.

## Earlier military affiliations

The [Army enlistment extract](https://catalog.archives.gov/id/1263923)
documents two entries before OSS was formally established:

- **James H. Mysberch**, recorded as **James H. Mysbergh** on the
  protected-reference-matched Army card, enlisted **October 15,
  1941**. The civilian category was wholesale manager. The index
  spelling is unchanged.
- **Thomas L. Myers**, recorded as **Thomas L. Myers Jr.** on the
  matched Army card, enlisted **April 25, 1942**. The civilian
  category was actor. Thomas E. Myers is a separate index record.

Both dates follow the establishment of COI and precede formal OSS
creation. Neither is an inferred transfer or immediate assignment.
The prior review observed the Mysbergh spelling in a Detachment
101 report, but the former repository link now returns unrelated
HTML instead of the PDF. This batch independently verifies the Army
spelling and exact protected linkage; it does not present that
historical report as newly inspected.

## Civilian categories, not employers

[Army code 002](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170)
records the actor category for both Thomas L. Myers Jr. and
Richard Myrick. Myrick's **July 6, 1942** date is on an Enlisted
Reserve Corps card, not proof of active duty or of when the work
fell relative to his first OSS assignment. Neither card names a
theater, troupe, studio, or workplace.
[Code 073](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
names Mysberch's category but identifies neither a business nor
an employment span. Codes 999 for Walter R. Myers and 993 for
William L. Myers stay uninterpreted, not coded as unemployment.

## Identity follow-up

The [May 29, 1947 Senate record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1947-pt5/pdf/GPO-CRECB-1947-pt5-7-1.pdf#page=38)
lists John E. Mysza under Air Corps. The printed reference is
obscured, so the scan cannot confirm the index field. It is an
unverified lead, not an earlier military assignment for this profile.
For Charles P. Myhra, an initialized Army namesake exists but
there is no comparable reference in the unranked index row. Harry
Myers's exact field did not match; **94** literal Army-name records
do not distinguish the indexed technician.

Request Entry A1-224, Box 549, location **230/86/37/04**, on
[printed page 336](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=336).
Prior high and critical priorities were preserved. The named
questions in the research queue distinguish identity, Army service,
and prior civilian work.

## Verified checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 789 (3.2967%) |
| Verified affiliation | 1,977 (8.2606%) |
| Requires archival review | 12,407 |
| Negative-protocol dispositions | 776 |
| Negative dispositions with one nonplanned log | 410 |
| Known commissioned within the one-log group | 48 |

Documented inspection is not proof that every protocol step is
complete. The [coverage report](research_coverage.json) contains
the exact confidence and status totals. Next for all personnel:
Box 550, page 336, row 43. Next for commissioned personnel:
Box 551, page 337, row 42.

Replay on a writable Batch 1287 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box549-recheck_batch-1288_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **15** unique attempt logs and five new claims
(two high, three qualified medium). Two research counters advanced
from 1 to 2 and thirteen from 3 to 4; the nonplanned log count and
cumulative counter are not interchangeable. All **930** tests
passed. SQLite integrity, foreign keys, printed data and row
membership comparisons, and the scan for seven populated
protected fields passed. No new organization was created. The
public site was not redeployed.
