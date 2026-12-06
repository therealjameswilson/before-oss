# Batch 1407: Box 671 documentary review

Visually checked all **24** filings in Box 671 at `230/86/39/07`:
[p. 405](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=405),
rows **42–46**, and
[p. 406](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=406),
rows **1–19**. All notes fields are blank. The original printed
names and grades are preserved, including **Egro Saarinew** and
**SP x 3C**.

## Findings

- **Alexander Sachs.** The [Roosevelt Library chronology](https://www.fdrlibrary.org/documents/356632/390886/findingaid_sachs.pdf/ab2a7ea0-a007-4d84-b339-a5588366a11f#page=2)
  documents his schooling, statistician work at **Lee Higginson & Co.**,
  investment work for **Walter Eugene Meyer**, and the **Lehman
  Corporation** research directorship before and during his vice
  presidency. Corporate employment and board membership are separate.
  Independent consulting began in **1942**; the [documented OSS
  designation](https://www.fdrlibrary.org/documents/356632/390886/findingaid_sachs.pdf/ab2a7ea0-a007-4d84-b339-a5588366a11f#page=3)
  is dated **March 22, 1944**. Independent practice continued into
  the OSS period; no military-to-OSS sequence is implied.
- Sachs's [client studies](https://www.fdrlibrary.org/documents/356632/390886/findingaid_sachs.pdf/ab2a7ea0-a007-4d84-b339-a5588366a11f#page=4)
  for **Cities Service Oil** and **United Gas Pipeline** are not
  evidence of payroll employment. The separately documented **Petroleum Industry
  War Council** advice was unpaid according to the [contemporary profile](https://www.newyorker.com/magazine/1945/12/01/the-contemporanious-memoranda-of-dr-sachs).
  Neither the advisory council nor the oil-company study adds Sachs to
  the employed-at-oil-companies list.
- **Eero Saarinen.** The [Yale finding aid](https://ead-pdfs.library.yale.edu/4418.pdf#page=5)
  and [1941 MoMA catalogue](https://assets.moma.org/documents/moma_catalogue_1803_300190105.pdf#page=53)
  distinguish Paris sculpture study, Yale architecture training, work
  in **Norman Bel Geddes's office**, collaboration with **Jarl Eklund**
  in Helsinki, and housing and planning work with the **Flint
  Institute of Research and Planning**. Neither the Swedish Theatre
  nor a World's Fair exhibit client is coded as his employer.
  The partnership is documented before and during OSS work. The
  unsupported **1942 partnership end date** was removed. Yale
  gives **1945** for the end of his OSS work, while the [CIA
  biography](https://www.cia.gov/stories/story/eero-saarinen-a-place-in-architectural-history/)
  gives **1944**; the disagreement is visible.
- **Army comparisons.** Of eight exact fields, **3** literal names
  agree, **1** supports a documented one-letter variant, **1**
  names a different person, and **3** miss. The shorter comparison
  misses. **Jacques Sabathe** and **Preston Saenz** have dated
  wartime Army records and broad civilian categories with no named
  employer. **Stanley J. Sabolepski** remains separate in spelling
  from the Army's **Sabolefski** variant; that record supports a
  qualified pre-OSS entry date, not an occupation. **Saul Sacks's**
  agreeing searchable record dates to **October 1946** and supplies
  no pre-OSS employment claim. **James B. Sackrider's** literal lead
  differs by one digit and is withheld.
- The [NARA Headquarters Detachment finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
  gives **Roll 12** for the Preston Saenz boundary and **Roll 13**
  for Eugene H. Saerchinger. Those are pull pointers, not inspected
  personnel cards or dated predecessor assignments.

## Coverage

Saved **24** attempts and **21** new affiliations; revised **4**
affiliations in place. Box dispositions: **13** archival review,
**4** identity review, **4** temporal review, **2** verified employer
and **1** conflict.
Printed fields, source IDs, person links and duplicate memberships
were unchanged. Six rows received updated derived identity evidence.

The staged checkpoint preserves all **23,978** linked rows and
**23,931** active profiles with documented research attempts, source
inspections and archival assessments. It now has **44,362** attempts,
**16,249** citations and **9,479** distinct documents. The verified
counts remain **816** named employers (**3.4098%**) and **2,181**
affiliations (**9.1137%**). **11,652** profiles currently have the
requires-archival-review status. See the [complete coverage, status
and confidence counts](research_coverage.md).

Repeat import, SQLite integrity and foreign keys, the automated
**200**-profile audit and all **18** targeted browser tests passed.
The Python suite ran **1,455** tests; its database-dependent skip
passed separately. The stage preserves every prior route: all
**23,931** direct profiles, **10** legacy routes and **26,235** HTML
files with no unresolved internal links. **55,670** distinct external
links were inventoried, not all fetched. The identifier audit found
**0** unexpected matches in **26,307** assets. The manifest verifies
**67** files (**200,245,676** bytes), SHA-256:
`ceb4127a13c3083c54d66cce559e500496bf99a14fe8fdc62ee2396864547188`.

This checkpoint is staged, not deployed. The independently verified
public site remains [Batch 1403](release_batch_1403.md).

Replay onto a private copy of the Batch 1406 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box671-closeout_batch-1407_2026-12-05.json
```

Next: **Box 672**, **30** filings across pp. **406–407**. Initial
comparison found **8** full-field agreements, **1** middle-initial
disagreement, **4** other disagreements, **1** full-field miss
and **1** shorter-field miss. None was imported with this batch.
