# Batch 1622 — restore personnel classifications

December 13, 2026. Restored **19 commissioned-status flags** (five true, 14 false) and **seven Allied/foreign-status flags** (all false) for **19 people**. No rank, military grade, archival identifier, source row, employment claim, historical research status, or attempt count changed.

The problem was an evidence-bundle serializer that wrote omitted nullable fields as explicit nulls. The importer correctly treats explicit null as an instruction to clear a value. The historical Batch 1619 and 1620 bundles therefore looked like clearance instructions although their underlying employment-review generators had no personnel classification updates. The Batch 1621 writer now preserves omission, and its audit fails if any personnel classification changes. A regression test checks both omission and deliberately explicit null.

The ordered history probe ran from Batch 1604 through 1621, including 18 closed checkpoints. It found two transitions that still left affected flags blank: Batch 1619 accounted for 15 commissioned and four Allied/foreign values, and Batch 1620 for four commissioned and three Allied/foreign values. Each recovery was tied to a specific serialized field in the affected evidence bundle, its non-null value in the immediately preceding archived database, and an unchanged historical personnel category. The repair will not overwrite a later explicit adjudication. This was not an audit of every earlier historical checkpoint or a new interpretation of disputed ranks.

The active commissioned filter now includes **2,562 commissioned**, **7,799 explicitly noncommissioned**, and **13,569 indeterminate** people. The Allied/foreign field has **426 true, 3,784 false, and 19,720 indeterminate** active records. The chronological probe and repair use no live API or credentials.

Both independently repaired copies passed SQLite integrity and foreign-key checks and matched on the changed tables. The [replay audit](audit_batch_1622_personnel_flags.json) preserves the full set of protected tables. All 26 review decisions were appended rather than replacing research history. All 147 Python tests passed; the latest [200-profile audit](profile_audit_batch_1622.md) also passed. The production website was not rebuilt or redeployed in this pass; the findings and repaired classifications are in the verified database.

Coverage is unchanged from the [London research batch](research_batch_1621_london_roster_and_campus_records.md): **23,978 index rows**, **23,930 active people**, **49,890 documented attempts**, **2,510 people with confirmed/high affiliations**, and **918 people with verified named employers or self-employment**. **9,477** primarily need archival review, and **8** indexed files have been examined. [Coverage JSON](research_coverage_batch_1622.json) lists all terminal and pending statuses and all affiliation confidence levels. Within named employment and self-employment as defined by the analytics predicate, including unpublished claims, there are **115 confirmed, 1,225 high, 403 medium, seven low, six conflicting, and one unresolved** claims.

```sh
python3 -m scripts.audit_personnel_flag_history --help
python3 -m scripts.restore_batch1622_personnel_flags --help
python3 -m scripts.stage_public_snapshot --help
```

The repair reads the four closed checkpoints and two historical bundles named in its source. Use two fresh copies of Batch 1621 to replay it. To avoid temporary-sort disk exhaustion during the documentary replay, the warmed local engine uses `PRAGMA temp_store=MEMORY` on each replay connection; this changes no query or persistence rules. Future reviews should prioritize the surviving chronology and personnel-file questions rather than treating classification restoration as additional research coverage.
