# Batch 1292: Box 553 and one out-of-sequence Box 565 filing

Rechecked **18** negative dispositions with one nonplanned log:
**17** in Box 553 on printed pages 338–339 and **one** Box 565
filing on page 338. Nine need original-file research, four need
identity review, two need temporal review and three now have
occupation-only results.

## A dated enlistment and an undated division roster

The [Army enlistment file](https://catalog.archives.gov/id/1263923)
records **Robert P. Neff** enlisting February 17, 1941,
before both COI and OSS. The nonshared protected reference and
compatible name link the card to **Robert P/R Neff** in the
[printed index, page 339](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=339).
The index reading is unchanged. Neither the card nor the index
identifies a subsequent posting immediately before OSS.

For **Charles J. Naura**, the [printed index, page 338](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=338)
places the out-of-sequence filing in **Box 565, location
230/86/37/06**. The card gives **Charles J. Nuara** with the same
nonshared protected reference. The [36th Infantry Division roster](https://texasmilitaryforcesmuseum.org/wp-content/uploads/2016/09/36thID-roster-part-2.pdf#page=13)
independently lists Charles J. Nuara as a private first class,
agreeing with the indexed grade. It does not date the assignment,
so the division is excluded from verified pre-OSS aggregates.
Use **230/86/37/04** for the other 17 Box 553 filings.

## Army categories do not identify employers

| Indexed person | Record date and type | Civilian category |
| --- | --- | --- |
| Charles J. Naura | December 3, 1942, enlistment | Elevator operator |
| Joseph Nechunskas | November 5, 1942, Enlisted Reserve Corps | Photographer |
| Dean B. Needham | September 17, 1942, Enlisted Reserve Corps | Athlete, sports instructor or sports official |
| Ralph R. Neff | July 14, 1943, enlistment | Decorator or window dresser |
| Robert P/R Neff | February 17, 1941, enlistment | Architect |

The [official code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170)
supports these qualified readings. The cards name no workplaces.
Four postdate formal OSS creation and do not locate the work in an
individual OSS chronology. Reserve card dates are not active-duty
induction dates. [Needham's obituary](https://www.legacy.com/us/obituaries/fortwayne/name/dean-needham-obituary?id=26273466)
reports OSS service and undated Indiana University Bloomington degrees;
it does not establish a pre-OSS student affiliation.

## Remaining identity and archival work

- Keep the printed note **Part sent** for N. L. Necci uninterpreted.
  The [1945 Army Register](https://archive.org/details/officialarmyregi1945unit)
  supplied no corroborating match for Necci, Martin E. Nedell, or
  William F. Nee.
- The original report needed to settle Nedell/Nodell OCR was
  [unavailable on recheck](link_check.md). Do not assign a namesake's
  profession or treat the previous reading as confirmed.
- Jacqueline H. Neff's A-prefixed field has seven following digits,
  outside the six-digit prefixed adapter. A literal-width scan found
  no match. No substitution, truncation or branch inference was made.
- The [OSS wartime roster](https://ossog.info/personnel.html) supports
  the Paul Nebenzahl linkage but does not establish an earlier unit or
  workplace. No original personnel file was newly reviewed.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a research attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,985 (8.2940%) |
| Requires archival review | 12,437 |
| Negative-protocol dispositions | 694 |
| Negative dispositions with one nonplanned log | 328 |
| Known commissioned within the one-log group | 39 |

Source inspection is not completion of the full research protocol.
The [coverage report](research_coverage.json) gives all claim and
status counts. The next all-personnel filing in the one-log
queue is Box 554, page 339, row 3; the first known commissioned
filing is row 4.

Apply to a writable Batch 1291 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box553-recheck_batch-1292_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **18** additional unique review logs, **seven**
claims (two high, five medium) and **25** claim-to-source links.
All **942** Python tests passed. SQLite integrity and foreign keys
passed; printed fields and source-to-person mappings stayed unchanged.
The website was not rebuilt or redeployed.
