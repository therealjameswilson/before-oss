# Batch 1303: Box 567 single-log dispositions

This audit revisited **20** Box 567 profiles previously marked
`no_reliable_result_after_protocol` with one nonplanned research log.
The filings are on printed pages
[346](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=346)
and [347](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=347)
at location **230/86/37/06**. Printed spelling, grade, row, box and
location were checked separately from evidence about each person.

## Justin McCortney O'Brien

The [December 1931 University of Chicago Magazine](https://campub.lib.uchicago.edu/text/?docId=mvol-0002-0024-0002)
names Justin McCortney O'Brien as a French instructor at Columbia.
The [Maison Française's wartime history](https://maisonfrancaise.columbia.edu/content/world-war-ii)
independently connects its French professor to OSS. A published archival
study cites his June 14, 1944 French Desk correspondence at NARA,
RG 226, Entry 210, Box 7; that original letter was not inspected.
The Australian painter Justin Maurice O'Brien is separately documented
with a different wartime service history.

**Columbia University is a documented earlier civilian employer.**
Neither source establishes his last civilian employer, his exact
commission or the assignment immediately before OSS. The official
index gives “Maj”; no promotion or service number is inferred from
the later career. Request the signed Box 567 jacket and dated Columbia
appointment/leave records.

## Five Army matches

| Indexed name | Army entry | Recorded civilian category |
| --- | --- | --- |
| John C Obrien | November 12, 1942 | 006: author, editor, or reporter |
| Joseph P Obrien | December 5, 1942 | 471: jeweler, watchmaker, goldsmith, or silversmith |
| Michael J Obrien | March 28, 1942 | 170: sales clerk |
| Richard Obrien | March 5, 1942 | 031: secondary-school teacher or principal |
| Joseph S Ochranek | April 21, 1942 | 770: fireman other than process fireman |

Full protected references are not published. The pinned Army
extract confirms nonshared matches for these filings. In Michael's
case the surname and initial agree and the card prints **Micheal**.
The transposition is retained as a variant, not as a replacement.
The card for Ochranek includes **Jr.**, which the index does not print.
The manual's PDF images 170, 171, 173 and 174 were visually checked.
None of these codes names the business, school or agency. The three
March/April entries precede formal OSS establishment, which does not
establish a direct transfer or identify an intervening unit.

Seven other filings need identity review and seven need original-file
follow-up. The unranked **Richard G Obrien** was not merged with the
sergeant. The **John R Obrien** journalist lead and **William G Obrien**
diplomatic-service lead are not verified person-to-file matches.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection and archival assessment | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 793 (3.3134%) |
| Verified affiliation | 2,003 (8.3692%) |
| Requires archival review | 12,509 |
| Negative-protocol dispositions | 507 |
| Negative dispositions with one nonplanned log | 141 |
| Known commissioned within the one-log group | 8 |

Next: **Box 568, page 347, row 9**; the first known commissioned
single-log filing is **page 347, row 14**. Logged source inspections
do not imply that research is complete. See [exact status and
confidence counts](research_coverage.json).

## Replay

On a writable copy of the Batch 1302 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box567-recheck_batch-1303_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The import adds **20** unique research attempts, **9** affiliations
and claims (four high, five medium), **33** claim-to-source links
and **19** citation records representing **6** newly covered source
documents. Replay adds no duplicates. SQLite integrity, foreign keys,
immutable index fields, person/source link membership and the protected
reference audit passed. All **976** Python tests and all seven checks
in the **200-profile** audit passed. This is the research checkpoint;
the [deployed website](release_batch_1300.md) remains on Batch 1300.
