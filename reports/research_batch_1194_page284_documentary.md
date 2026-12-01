# Batch 1194: page 284 documentary checkpoint (working data)

Three [printed profiles](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=284)
have first reviews and **10 high-confidence claims**. The remainder
of page 284 has **41** profiles awaiting a first attempt; two
previously reviewed profiles remain unchanged.

- **Pardee Lowe:** [Hoover’s collection guide](https://oac.cdlib.org/findaid/ark:/13030/kt1h4nd95j)
  names **Wah Chang Trading Corporation** as his last identifiable
  civilian employer before Army entry in July 1942. The Army card
  independently dates entry and corroborates the printed name and
  protected field. The guide also distinguishes Stanford and Harvard
  Business School education, research for Richard T. LaPiere, and an
  Institute of Pacific Relations-funded project. None is assumed
  to establish a separate salaried university position. The first
  OSS assignment date is not yet known.
- **Dyno Lowenstein:** [Peter Pirker](https://www.uibk.ac.at/media/filer_public/7d/ca/7dcacd69-c231-4c79-b667-a26d0b366c63/der_sommer_des_europaischen_widerstands.pdf#page=2)
  documents Army work before his May 1943 OSS application. The
  exact-field Army record independently records November 1942 entry.
  The scholarly account identifies earlier refugee assistance with
  the Emergency Rescue Committee and school attendance in Berlin.
  Neither is classified as paid employment, and application is not
  the same date as transfer. The umlaut is an attested alternate
  spelling, not a change to the printed name.
- **LeRoy E. Luberg:** the [university alumni account](https://www.uwrf.edu/alumni/distinguished-alumni-recipients)
  names his earlier work as principal of Madison’s West Junior High
  School and distinguishes it from his subsequent Army entry and
  OSS major grade. The later university staff position is excluded.
  The exact duration and last pre-service job remain unproved.

Working totals: **23,978** linked originals, **23,933** active
profiles, **23,602 (98.6170%)** with a recorded first attempt,
**740 (3.0920%)** verified named employers, **1,802 (7.5294%)**
verified affiliations, and **22,394 (93.5695%)** archival follow-up
assessments. **331** are not started and **984** are in progress.
There are **12,131** citations and **7,379** source documents.
Claims: **2,112 confirmed**, **6,885 high**, **4,569 medium**,
**535 low**, **513 conflicting**, and **5 unresolved**. The structural
checks and foreign keys passed. These results are not yet public.

Resume from private `research/backups/batch1194-page284-documentary.sqlite`
or replay on a copy of the [page 283 final checkpoint](research_batch_1193_page283_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page284-documentary_batch-1194_2026-12-01.json
```

When importing the Army candidate pass, preserve the two documentary
outcomes for rows 13 and 15. The matched Army cards support their
identity and entry dates and must not replace the documented civilian
and institutional evidence.
