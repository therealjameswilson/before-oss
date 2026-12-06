# Batch 1412: Box 676 documentary review

Visually checked all **17** Box 676 rows, numbered **25–41** on
[printed p. 408](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=408),
at `230/86/40/01`. The raw and normalized index fields and all
row-to-person links are unchanged. A new possible-duplicate group
contains the two distinct Sangari/Sanzari profiles; no merger occurred.

- **Jordan F. Santina.** The [wartime OSS board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=35)
  names **Jordan B. Santina**; the Army card reads **Jordan E.**
  The exact protected field, rare name and May 18, 1942 entry date
  agree with the Army evidence. The interview supports earlier
  infantry basic training and waiting tables as civilian work.
  It dates OSS assignment to **August 1943** without naming a
  restaurant, identifying a later pre-OSS unit, or showing that basic
  training directly preceded the transfer. All three initials remain
  visible as printed, without transcribing the field.
- **Alfred N. Sangari and Alfred N. Sanzari.** One surname letter
  differs, but the uncommon initialized name and printed sergeant
  grade invite comparison with [Box 677, p. 409](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=409).
  Sangari's field is blank. Neither the
  [1973 congressional tribute](https://www.govinfo.gov/content/pkg/GPO-CRECB-1973-pt28/pdf/GPO-CRECB-1973-pt28-7-3.pdf)
  nor the [company history](https://sanzari.com/building-a-legacy-video/)
  bridges the spellings. Sanzari's existing sheet-metal occupation
  remains attached only to Sanzari.
- **Other Army checks.** Ten unshared full fields yielded six full-name
  agreements, two middle-initial differences, one substantive change
  and one miss. **Daniel M. Sannit** remains qualified: the Army card
  reads N and lists the student category. A postwar publication
  crediting a Daniel M. Sannit does not determine his wartime school.
  **Victor L. Sanko's** reserve entry does not establish activation.
  The residual **Melvin E. Sangwin** code identifies neither an
  occupation nor unemployment. No job was attributed to **Edward
  G. Santangelo** from the conflicting card or the unbridged literal
  leads.

## Coverage

Saved **18** attempts and **16** affiliations. Box 676 dispositions:
**8** archival-file reviews, **4** temporal reviews, **3**
identity reviews, **1** conflict and **1** occupation-only case. The
companion Sanzari profile retains its earlier occupation-only result.
The checkpoint has **44,477** attempts, **16,341** citations and
**9,524** distinct source documents.

All **23,978** source rows are linked; all **23,931** profiles have a
documented attempt, source inspection and archival assessment.
Verified named employers remain **816** (**3.4098%**); verified
affiliations rise to **2,190** (**9.1513%**). **11,598** profiles are
marked as requiring archival review. [Full status and claim counts](research_coverage.md).

## Checkpoint verification

The evidence import was replayed twice without adding duplicate
records. SQLite integrity and foreign-key checks passed; the raw and
normalized index rows and row-to-person links were identical before and
after import. The automated stratified audit covered 200 profiles.
The Python suite passed with one checkpoint-dependent test skipped in
the default run; the four tests in that module then passed against the
private checkpoint.

The staged GitHub Pages build produced **26,247** HTML pages and kept
every Batch 1411 route. All internal links resolved; **55,704** external
URLs were inventoried, not all fetched. The identifier-redaction scan
found no unexpected boundary matches across **26,319** files.
**24** targeted browser checks passed across desktop, phone and tablet.
All **67** public-manifest assets were verified (SHA-256:
`9e6ba6696aebda8258c2717bcb83a75f7fbd90e890a5bca0e415ed42a86ed8d1`).
This validation concerns the staged build, not a new live Pages release.

Replay on a private copy of the Batch 1411 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box676-closeout_batch-1412_2026-12-05.json
```

Next: **Box 677**, **24** filings on p. **408**, rows **42–46**, and
p. **409**, rows **1–19**. Its Sanzari filing has a pair review here,
not a full new Box 677 review.
