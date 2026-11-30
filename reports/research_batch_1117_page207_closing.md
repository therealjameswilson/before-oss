# Batch 1117 — page 207 first-review closure

All **46** printed rows on page 207 remain linked to **46** distinct
profiles and have saved first reviews: [Hideo Hoshide](research_batch_1117_page207_hoshide.md),
the [17 Army and career reviews](research_batch_1117_page207_army_careers.md),
and the **28** reviews recorded in this closing bundle. A first review
does not mean that an employer or a complete chronology was found.

- **Hideo Hoshide:** the [1940 sports-page masthead](https://downloads.densho.org/ddr-densho-96/ddr-densho-96-698-mezzanine-d2cf279e2e.pdf)
  documents earlier employment at *The Japanese American Courier*;
  the [1944 Minidoka masthead](https://downloads.densho.org/ddr-densho-119/ddr-densho-119-102-mezzanine-fdfc95d4f4.pdf)
  gives a camp newspaper role, not federal payroll status.
  The index's original `Hideo / Hoshicle` columns remain intact.
- **Joseph L. Hilger:** [wartime OSS board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  confirm the State of Illinois as his civilian employer, and date his
  intervening Army service. The earlier civilian appointment is not
  tagged as his last civilian job because the interview does not say so.
- **David Baines Higginbottom:** [Princeton's memorial](https://paw.princeton.edu/memorial/david-baines-higginbottom-41)
  separates undergraduate study from Army service. Neither Princeton
  employment nor the final Army office before OSS is asserted.
- **Gene A. Hill:** the [NARA finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf)
  begins Box 100, Roll 7 of enlisted personnel morning-report cards
  with his name. This is a retrieval pointer, not a viewed card or a
  chronology. A separate 1946 name-only Army result is not linked.
- **Unresolved candidates:** the Army name sweep compared **9,200,232**
  official records for the last 28 profiles. It found **71** unlinked
  Army entries for George W. Hill and **26** for John F. Higgins. The
  Robert L. and Robert J. Hiegel filings remain distinct; a bank
  trade notice neither resolves the lieutenant's identity nor names a
  definite job for him. The Federal Register-style OCR results for
  other names were inspected, not treated as final citations.

## Working coverage

- Index: **23,978/23,978** source rows linked to **23,934** active
  person entities, with **715** possible duplicate groups.
- Saved research attempt: **20,482/23,934 (85.5770%)**.
  **3,452** people await first review. The current sequence continues
  on page 208; earlier gaps are still in scope.
- Verified named employers: **641 (2.6782%)**. Verified affiliations:
  **1,461 (6.1043%)**. They are not interchangeable.
- Assessed for archival follow-up: **19,241 (80.3919%)**. Of the
  project's profiles, **11,172** currently carry
  `requires_archival_review`, and assessment is not inspection.
- **9,873** claim-linked citations across **5,766** source documents.
  Named employment claims: **77 confirmed**, **771 high**, **282
  medium**, **2 low**, **1 conflicting**, **0 unresolved**. The full
  current outcomes are listed in the [coverage report](research_coverage.md).

SQLite integrity and foreign-key checks, **550** Python tests, **81**
browser checks, and the **200**-profile audit passed. The two complete
site builds matched; [link and redaction results](link_check.md) are
reported separately.

Resume from `batch1117-page207-closing.sqlite`. From the earlier page
207 checkpoint the last 28 dispositions can be replayed with:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page207-closing_batch-1117_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
