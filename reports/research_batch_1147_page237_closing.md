# Batch 1147 — page 237 first-review closure

All **46** printed rows have individual outcomes, including **27**
first reviews added at closure. Page statuses are **1 completed**,
**24 awaiting identity review**, **7 awaiting chronology review**,
**2 occupation-only**, and **12 requiring archival review**. First
review of a page is not inspection of the original personnel folders
or exhaustion of the research protocol.

- **Robert Prather Joyce:** The [Yale finding aid](https://ead-pdfs.library.yale.edu/3584.pdf#page=4),
  MS 1901, explicitly says he resigned from the U.S. Foreign Service
  and joined OSS in November 1943. The [February 1938](https://afsa.org/sites/default/files/fsj-1938-02-february_0.pdf#page=26)
  and [January 1941](https://afsa.org/sites/default/files/fsj-1941-01-january_0.pdf)
  Foreign Service Journals corroborate distinct State Department work
  and the later Havana posting. Belgrade and Havana are earlier
  postings; the day he left Havana and the exact OSS appointment day
  are not established. A proposed brief assignment in Bogotá is not
  a completed appointment claim. Foreign Service is a government
  affiliation, not a private employer.
- **Lorents R. Jorgensen:** [Ken Ringle's interview-based report](https://www.washingtonpost.com/archive/lifestyle/2000/10/27/lasting-lessons-from-long-ago-china/12f6e743-c035-4d8a-9136-60aa58ec3db7/)
  identifies the Shanghai American School student and describes
  later college attendance and induction into the Army before OSS.
  Separate 2007 notices corroborate the unusual exact name and the
  reported middle-name expansion. The college remains unnamed.
  The Army sequence is qualified: no military unit or date of
  handover was verified, and no immediate role or civilian employer
  is asserted. Yale's [Pagoda holdings](https://ead-pdfs.library.yale.edu/5402.pdf#page=9)
  identify a way to check individual school years.
- **Held cases:** The [1943 Hattiesburg clipping](https://442sd.org/learn/clippings/)
  and [Army school newsletter](https://downloads.densho.org/ddr-csujad-49/ddr-csujad-49-128-mezzanine-8d5f02efb8.pdf#page=3)
  provide a lead for Reid Jorgensen, not a dated bridge to the OSS
  folder. A contemporary [Oregon clipping](https://oregonnews.uoregon.edu/lccn/sn99063862/1933-09-21/ed-1/seq-4.pdf)
  contains a Girl Scout captain title, not military corroboration
  for Maurice Judd. `Ricahrd` remains as printed, with Richard used
  only during discovery. No variants were silently merged.
- The [opening](research_batch_1147_page237_opening.md) and
  [documentary](research_batch_1147_page237_documentary.md) reviews
  include the earlier Jozsa/Judd cases, five qualified Army observations
  and the Jourden naval chronology; those reviews remain unchanged.

## Coverage

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 / 23,978 | 100% |
| Active profiles with a saved research attempt | 21,744 / 23,933 | 90.8536% |
| Verified named employer | 671 / 23,933 | 2.8037% |
| Broader verified affiliation evidence | 1,566 / 23,933 | 6.5433% |
| Assessed for archival follow-up | 20,473 / 23,933 | 85.5430% |

**2,189** people await a first review. **11,478** are explicitly marked
for archival review, which does not mean a file was inspected.
Closure added **five high** and **two medium** claims and **28**
claim-to-source links, with no new verified named employer. Across
all types the active database has **2,099 confirmed**, **6,460 high**,
**4,084 medium**, **531 low**, **509 conflicting**, and **5 unresolved**
claims. It stores **10,712** source records representing **6,335**
unique documents, **716** possible duplicate groups, and **647**
conflicting profiles. The reviewed public data uses **8,741** sources.

Row, box and entity checks, SQLite integrity and foreign keys, repeated
imports, **605** Python tests, and the automated **200-profile** audit
passed. No live Catalog API queries were needed. The batch test covers
the three newly evidenced paths, held records and original spellings.

## Resume

Use `batch1147-page237-closing.sqlite` in the private backup directory,
or replay into a copy of the [documentary checkpoint](research_batch_1147_page237_documentary.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-robert-p-joyce_batch-1147_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-lorents-r-jorgensen_batch-1147_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page237-closing_batch-1147_2026-11-30.json
```

Start page 238 after release verification. Prioritize distinctive names
and dated records with a reliable identity link, then record remaining
namesake and archive decisions individually. No case was marked as
having no reliable result after protocol from these checks alone.
