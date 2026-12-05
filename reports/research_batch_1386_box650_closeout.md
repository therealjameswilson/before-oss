# Batch 1386: Box 650 documentary review

Reviewed all **28** printed Box 650 filings at **230/86/39/04**:
printed p. **394** row **46**, and p. **395** rows **1–27**. Page
crops confirmed the `CPC-3`, `T-2`, `SP-7`, and `CBM` labels,
the `Jr.` forms, and the private's literal clipped `docume` note.
Both William A. Roberts records remain separate. The two H. B.
civilian surname filings across Boxes 649 and 650 and the separate
military Henry B. filing likewise were not merged.

## Findings and limits

- **Henry L. Roberts.** The [American Historical Association's
  December 1941 list](https://www.govinfo.gov/content/pkg/SERIALSET-10750_00_00/pdf/SERIALSET-10750_00_00.pdf#page=21)
  gives Henry Lithgow Roberts's Yale dissertation topic.
  [Dartmouth's memorial](https://archive.dartmouthalumnimagazine.com/article/1972/12/1/deaths)
  gives the 1938 undergraduate and 1942 doctoral degrees and wartime
  Navy/OSS service. [Leopold Haimson's memorial](https://doi.org/10.1017/S0037677900156773)
  and [Morgan Cary's firsthand recollection](https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf#page=115)
  corroborate the candidate's identity and work in Romania.
  The [July 1944 Naval Reserve register](https://archive.org/details/registerofcommis144unit/page/n1105/mode/1up)
  contains two Henry L. Roberts ensigns. One birth-year entry agrees
  with the historian, but neither OCR field corroborates the indexed
  officer's protected identifier; the index says `Lt`. No conclusion
  about rank progression or first assignment is warranted. The
  projection gives Yale as **student status on a probable match**,
  never as an employer or verified immediate predecessor.
- **Marcus Roberts.** Exact name and protected-field agreement
  establishes Army enlistment on February 3, 1941, before OSS
  creation. The matching Army card records the general-farm-hands
  category. It supplies neither the farm's name nor his last unit
  before OSS. The two documented observations are high confidence;
  no gap is filled with an assumed employer or direct transfer.
- **Henry B. Roberts and five other Army observations.** His July
  1942 card records Enlisted Reserve Corps entry, not the date he
  reported for active duty. [NARA's original code table](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  assigns **9-02** to automobile manufacture and **9-03** to
  aircraft construction. The existing Batch 1346 MacDowell
  correction remains intact. The other cards add chauffeur/driver,
  animal and livestock farm hand, secondary school teacher or
  principal, file clerk, and general industry clerk categories.
  None identifies a specific job or employer, or dates first OSS duty.
- **Identity holds.** Walter R. Roberts's [first-person account](https://law-journals-books.vlex.com/vid/voice-america-origins-recollections-69719005)
  documents Harvard Law School research and federal foreign-information
  work for that author; it does not establish that he is the indexed
  Walter Roberts or that those duties immediately preceded OSS.
  Arthur C. Robertson's prior substantive Army-name conflict was
  reproduced; no date or occupation was transferred from the
  mismatched card. Arthur R. Robertson's exact comparison and
  the shorter-field comparisons for the CBM and Sterling C.
  Robertson supplied no matching Army card, not proof of absent service.

## Checkpoint and verification

Added **28** reviewed attempts, **15** public claims (**2** high,
**13** qualified medium), and **14** citation records to **7**
additional distinct documents. Box outcomes: **18** archival-review,
**7** temporal-review, **1** identity-review, **1** occupation-only,
and **1** retained conflict. No new named employer was verified.

**23,978** printed rows remain linked to **23,932** active profiles,
all with a documented attempt, source inspection, and archival
assessment. **43,863** attempts are logged. **811** profiles have a
verified named employer (**3.3888%**), **2,140** have a verified
affiliation (**8.9420%**), and **11,882** remain in archival-review
status. The checkpoint has **15,816** citations to **9,224** unique
documents. See the [coverage report](research_coverage.md) for the
complete status and confidence totals. Source inspection is not
completion of the historical research protocol.

SQLite integrity, foreign keys, repeat import, preserved printed
fields and link keys all passed. The seven checks in the 200-profile
audit passed, and all **28** Box 650 profiles were checked in the
staged projection. **1,372** Python cases passed including the
checkpoint-only fixture run separately. The staged snapshot has
**16,313** public claims. Its manifest verified **67** assets
(**196,830,869 bytes**); no unexpected full identifiers were found
across **69** artifacts. Manifest SHA-256:
`b60b78ae10b6571ef07d8d47aef7081111f846565847a5c0f9ea72564165c13e`.
This batch was staged, not deployed. Live Batch 1382 still reports
**811** verified-employer profiles, **2,137** verified-affiliation
profiles, and **16,267** public claims.

Replay the [evidence bundle](../research/evidence-box650-closeout_batch-1386_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box650-closeout_batch-1386_2026-12-05.json
```

Next: Box **651**, **21** filings on printed p. **395**, rows
**28–46**, and p. **396**, rows **1–2**.
