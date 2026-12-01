# Batch 1192: page 282 opening checkpoint (working data)

The [printed page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=282)
has **46 original rows**, each preserved as a separate profile. The
printed names were checked against the facsimile. This stage records
**14 first reviews** and **4 cited claims** (**3 high**, **1 qualified
medium**). **32** profiles on the page still await a first attempt.

- The **12** exact-field Army candidates yielded **5 accepted
  identity comparisons** and **7 holds**. Four occupational
  categories are recorded: **Lavell A. Long** (general farm hand),
  **Sammie Long** (machine-shop work), **Virgil Looney** (combined
  welding and flame-cutting category), and **Earl H. Look** (qualified
  managerial category). None supplies a named employer.
- **Joseph A. Lonie's** matching card dates to November 1945, after
  the [termination of OSS](https://www.archives.gov/federal-register/executive-orders/1945-truman.html).
  It helps identify the person but supplies no earlier occupational
  claim. The two **Samuel Long** card-name defects, common-name
  matches, and the Lo Presti spacing variant remain unresolved.
- **Frederick Loofbourrow** and **Frederick Loofburrow** remain
  separate, unnumbered filings. The [U.S. Archives report](https://www.archives.gov/iwg/reports/june-2000.html)
  identifies a historical **Frederick R. Loofbourow**. A [Swiss
  study](https://www.sem.admin.ch/dam/sem/de/data/publiservice/service/forschung/2003-prominente-fluechtlinge-im-schweizer-exil-dfi.pdf.download.pdf/2003-prominente-fluechtlinge-im-schweizer-exil-dfi.pdf#page=53)
  describes his 1942 federal Board of Economic Warfare posting.
  [Peter Kamber](https://peterkamber.de/index.php/de/silone) reproduces
  a note from Neal Petersen's book reporting prewar **Standard Oil
  of New Jersey** work. The original book page and signed personnel
  files remain to be checked. Neither the federal assignment nor
  the oil lead is attached as a fact to either index profile. This
  is a targeted archive request, not a new Oil Companies listing.

The working database links **23,978/23,978** originals. Of **23,933**
active profiles, **23,523 (98.2869%)** have a recorded attempt,
**734 (3.0669%)** have a verified named employer, **1,792 (7.4876%)**
have a verified affiliation, and **22,319 (93.2562%)** have an
archival follow-up assessment. **410** await first review and **984**
are in progress. The working database has **12,070** citations and
**7,329** distinct evidence documents. Claim counts: **2,112 confirmed**,
**6,862 high**, **4,562 medium**, **535 low**, **513 conflicting**,
and **5 unresolved**.

SQLite integrity, foreign keys and opening-stage regression tests
passed. No physical dossier was opened. The
[verified public release](release_batch_1191_page281.md) is still
through page 281.

## Resume

Use private `research/backups/batch1192-page282-opening.sqlite`, or
replay on a copy of the [page 281 checkpoint](research_batch_1191_page281_closeout.md)
with its saved Army candidates:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page282-army_batch-1192_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1192_page282_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page282-loofbourow_batch-1192_2026-12-01.json
```
