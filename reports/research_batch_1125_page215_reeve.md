# Batch 1125 — page 215 opening checkpoint

**Reeve Hoover (p. 215/29).** The [Yale alumni record](https://www.mindmapchannel.com/Obit/Yale%20Obit%201951-52.pdf)
names Arthur Reeve Hoover, details his earlier civilian career, and dates
the OSS appointment to January 1944. A [March 1944 OSS order](https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100140007-2.pdf)
independently corroborates the distinctive indexed name and Army career.
The scanned Yale leaf (printed p. 198) also resolves an OCR error in the
name Clarke, Sinsabaugh & Co.

- The Columbia Title Insurance Co. is a named earlier employer.
- The mortgage partnership, investment-firm association, and 1939
  corporate office are documented separately without inferring salaried
  employment or a last civilian employer.
- The senior instructor posting at the Armored School, Fort Knox, is
  the best-supported immediate predecessor to the January 1944 OSS
  assignment. The exact transfer day is not documented.

The local working database has **23,978/23,978** linked source rows;
**20,798/23,934 (86.8973%)** people with a saved attempt;
**651 (2.7200%)** with a verified named employer; **1,485 (6.2046%)**
with a verified affiliation; and **19,524 (81.5743%)** assessed for
archival follow-up. **3,136** people still await a first review, including
**43** on page 215. See the [working coverage ledger](research_coverage.md).
The [public site](release_batch_1124.md) still serves Batch 1124.

The SQLite quick and foreign-key checks and the 200-profile audit
passed. A scratch export changed only Reeve Hoover's profile, kept
civilian employment and military assignment separate, and found no
unexpected full protected identifier across its 69 assets.

Resume from the private `batch1125-page215-reeve-reviewed.sqlite`
checkpoint. To replay the new evidence over the Batch 1124 closing
database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page215-reeve-hoover_batch-1125_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
