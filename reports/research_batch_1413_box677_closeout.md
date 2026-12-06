# Batch 1413: Box 677 documentary review

Visually checked all **24** filings at `230/86/40/01`:
[p. 408](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=408),
rows **42–46**, and
[p. 409](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=409),
rows **1–19**. No source row or link was removed or reassigned. The
import refreshed entity-resolution evidence in twelve rows and twelve
links; the raw fields, normalized values, and membership of all
possible-duplicate groups were unchanged.

- **Clyde B. Sargent:** The [Kennan Institute archival guide](https://tile.loc.gov/storage-services/service/gdc/gdclccn/81/00/63/06/81006306/81006306.pdf#page=102),
  entry 655 for Hoover's 1941–1947 letter extracts, identifies him
  as a Cheeloo University professor in Chengtu in **1941**.
  [Bowdoin's account](https://obituaries.bowdoin.edu/robert-m-sargent-58/)
  independently names the university in **1936**. Neither dates his
  departure or establishes continuous employment through 1943.
  The earlier named employer remains verified, but the overstated
  end year, immediate predecessor, and last-civilian-employer
  classifications were removed. The superseded last-employer assertion
  remains in the private audit trail.
- **Julia S. Sapp:** The aviation archive lists Julia Sapp Bower with
  [Class 43-W-3 trainees](https://twu.edu/library/womans-collection/collections/women-airforce-service-pilots-official-archive/research/training-classes/wafs--wasp-class-of-1943/wasp-class-43-w-3/)
  and [Class 43-W-4 graduates](https://twu.edu/library/womans-collection/collections/women-airforce-service-pilots-official-archive/research/training-classes/wafs--wasp-class-of-1943/wasp-class-43-w-4/).
  The [Congressional Record](https://www.govinfo.gov/link/crec/155/E/1457#page=1)
  corroborates the latter with the middle initial. The available sources
  do not date the individual move between classes. Her **December 7,
  1944** staff title is evidence of a role on that date, not termination
  or an OSS transfer. Flight training is a qualified civilian government
  affiliation, not a military commission or employer inference.
- **Joe J. Sardella:** The initialized name, private grade and complete
  protected field agree with the [Company B roster](https://ww2-airborne.us/units/505/rosters/505_roster_b.html)
  and the Army intake card. The roster is a compilation of unstated
  independence and does not date the duty or establish an immediate
  affiliation. The sheet-metal category and the unit observation are
  separate; neither names a civilian employer.
- **Army crosswalk:** There are **14** unshared full-length fields:
  **7** literal agreements, **1** one-letter surname variant
  (Sapierza/Sapienza, with the same first name and initial), **4**
  substantively different names, and **2** misses. Four shorter
  padding probes also missed. Seventeen bounded literal probes
  produced one or more candidates, including unresolved near-field
  leads for Santucci, Santulli, Sanzari, Sapna, and Saris. No other
  person's occupation was imported. Sanzari's supported earlier
  occupation remains distinct from Sangari's unnumbered filing.
  The occupation for **Robert E. Sare** covers filling stations or
  parking lots; it does not identify an oil-company employer.
- **Postwar records:** TIME documents Jacques Sarlie's later
  investment and art-market activity; a federal copyright entry
  credits a Rudolf Sarlie in 1950. Neither supports pre-OSS work.

## Coverage

The database added **24** attempts, **18** affiliations, and **26**
citation records. Two existing affiliations were corrected in place.
Box dispositions: **6** require archival review, **6** need identity
review, **7** need temporal review, **3** are explicit conflicts,
**1** has an occupation-only result, and **1** has a documented
earlier employer. Project totals are **44,501** attempts, **16,367**
citations and **9,535** distinct source documents.

All **23,978** printed rows remain linked. All **23,931** profiles
have a documented attempt, initial source inspection, and archival
assessment. **2,192** profiles have a verified affiliation
(**9.1597%**); **816** have a verified named employer (**3.4098%**).
**11,586** profiles have archival review as their main research
status; others can still need a file to resolve identity or timing.
[Exact claim confidence, status, and audit counts](research_coverage.md).

## Verification and replay

Both imports produced the same durable result counts. SQLite integrity
and foreign-key checks, the **200**-profile automated audit, and
the **1,470**-test Python suite passed. The one ingestion-dependent skip
passed in a separate run against the private checkpoint. **24**
targeted browser tests passed across desktop, phone and tablet.

The staged static build produced **26,249** HTML routes. It kept
every Batch 1412 route, with **23,931** direct profiles across **26**
shards and **10** legacy routes. All internal links resolved;
**55,712** external URLs were inventoried, not fetched in full.
The identifier scan found no unexpected boundary matches across
**26,321** artifacts. The manifest verified **67** assets
(**201,244,557** bytes). SHA-256:
`d2cf5e6c5dae17fa79c98e55f918cfbfbfb4232369e378716249e13febd80a61`.
This is a staged build, not a Pages deployment.

To replay on a private copy of the Batch 1412 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box677-closeout_batch-1413_2026-12-05.json
```

Next: **Box 678**, **25** filings on p. **409**, rows **20–44**.
The page image and box boundaries have been checked. Keep the earlier
teaching, self-employment, and student roles on their own timelines.
