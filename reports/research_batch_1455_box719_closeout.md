# Batch 1455: Box 719 documentary review

Reviewed all **7** filings at `230/86/40/07` on [printed
p. 432, rows 13–19](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=432).
Original source fields and row-to-person membership are unchanged.

## Findings

- **Miriam Sluchan:** An [Atlantic City conference
  record](https://fbcoverup.com/docs/library/1943-11-01-Miscellenous-File-S-1265-0000-0008-00001-Atlantic-City-Conference-163-pgs-United-Nations-Relief-and-Rehabilitation-Administration-%28UNRRA%29-Nov-01-1943.pdf#page=110)
  lists her with the UNRRA Secretariat in 1943, and the
  [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1944-pt3/pdf/GPO-CRECB-1944-pt3-1.pdf#page=67)
  names her as a UNRRA employee in 1944. Neither establishes
  the date of her OSS entry or independently links her to
  the OSS filing. The UNRRA employment remains qualified
  and does not count as a verified pre-OSS employer. The
  [1940 Hunter program](https://library.hunter.cuny.edu/sites/default/files/documents/archives/commencements/77th_commencement_06191940.pdf#page=10)
  lists an A.B. candidate, not a confirmed degree. Lillian
  Sluchan remains distinct and has no attributed employer.
- **Peter Sluiter:** The [Islip town service
  history](https://worldwartwoveterans.org/wp-content/uploads/2021/11/Islip-Towns-World-War-Two-Effort-Part-4-of-4.pdf#page=144)
  describes high-school attendance without naming the
  school, a self-operated West Sayville meat market, a
  January 1943 Army call and an earlier military police
  posting at Camp Swift. His later OSS transfer is explicit,
  but the exact sending unit and timing of his cook duties
  are not. The date of the Army call is not a documented
  date that the market closed.
- **John M Sluzevich:** A match on the protected officer
  field and initialized full name links the filing to the
  [War Department-based profile](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/sluzevichjm.pdf#page=1).
  A separate [class heading](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=38)
  and [class roster](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=40)
  place him in Fort Sill's July–September 1942 officer
  candidate class; those dates are not individual posting
  or commissioning orders. The wartime artillery role does
  not establish the timing of his OSS assignment.
- **Army cross-checks:** Four nonshared exact comparisons
  yielded two exact name agreements, one spelling discrepancy
  and one miss. A padded comparison also missed. Three
  distinct records had bounded literal-name leads. Chester
  Slupski's driving and Maurice Slyder's metalworking codes
  do not name workplaces. Jack F Slyder's card reads
  **Slyper** and shares the protected field; the card's
  wholesale-manager category remains qualified.

## Database audit and replay

Added **7** documented attempts, **10** affiliations,
**10** claims (**4** high, **6** medium), **14** citations
and **9** distinct source documents. Seven existing claims were
revised, one of them upgraded to confirmed identity. Current
Box 719 dispositions: **3** temporal reviews, **2** identity
reviews, **1** primary archival review and **1** earlier
employment finding (self-employment).

All **23,978** index rows are linked. All **23,930** active
profiles have at least one logged attempt, source inspection
and archival assessment. The checkpoint records **45,558**
attempts, **17,394** citations and **9,940** distinct source
documents. **827** people (**3.4559%**) have a verified named
employer; **2,257** (**9.4317%**) have a verified affiliation.
**10,950** are assigned to primary archival review. An attempt
or archival assessment does not constitute a finished career.

The durable SQLite checkpoint survived a restart that
cleared the temporary checkout. The recovered bundle replayed
twice on Batch 1454 with identical material values in nine
tables, including claims, source links, organizations and
person entities. Database integrity, foreign keys and the
200-profile audit passed. The recovery script limits itself
to audited records and does not read private source-row fields.

## Staged website

The production build contains **26,324** routes plus 404,
including pages for the two newly documented organizations.
All **23,930** profiles match the **26** public shards; all
**11** legacy profile URLs resolve. Internal link checks
passed across **26,325** HTML files; **56,021** external
URLs were inventoried, not all requested. Type checks,
**1,650** Python tests and **87** selected browser checks
passed, including **30** accessibility checks across phone,
tablet and desktop.

All **67** manifest assets match (**209,100,459** bytes).
The independent identifier audit found **0** unexpected
matches across **26,397** artifacts. Staged manifest SHA-256:
`554ef113ccc2113db161402fc5ede4b2103c8567a66888311d8c0675494dd6bd`.

Replay on a private copy of Batch 1454:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box719-closeout_batch-1455_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

This batch is not yet deployed. The cumulative
[Batch 1452 release](release_batch_1452.md) remains public.
Next: [Box 720](../research/box720-opening_2026-12-06.md),
**25** filings.
