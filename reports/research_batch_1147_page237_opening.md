# Batch 1147 — page 237 opening checkpoint

The first **three** individual reviews on page 237 cover rows 42–44
in Box 385. The bounded Army comparison of the whole page returned
**11/12** exact eight-digit hits and **0/6** optional padded hits.
Only two exact hits are accepted in this checkpoint, after comparison
with the rendered original name and surname fields and the historic
codebook. The redownloaded **522-page** NARA index matched the pinned
provenance hash; the unavailable local copy was not overwritten.

- **Michael Jozsa:** The nonshared protected field and name match in
  the March 5, 1941 Army entry; an
  [OSS historical roster](https://ossog.info/personnel.html)
  independently lists Technical Sergeant M. Jozsa. Code 8-84
  records civilian structural or ornamental metal work. It does not
  identify a shop, company, or job dates, or describe his wartime duties.
- **Mike Jozsa:** This index row is separate and its protected field
  differs. It gives no grade and the optional padded check has no
  match. Neither the grade nor the civilian metal-work category is
  transferred. A possible connection must be verified in the original
  files, not assumed from the first names.
- **Albert E. Judd Jr.:** The Army entry dated January 27, 1941
  agrees with the nonshared field, the E. initial and Junior suffix.
  Code 0-03 gives the civilian architect category without naming a
  firm. The PDF's `Albert, Jr.` and separate `E` columns remain intact.

This checkpoint adds **two high-confidence occupation claims** and
**nine** claim-to-source links. Neither claim gives an immediate
predecessor or last civilian employer. The [Army codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
locators are physical pp. 174 (metal work) and 170 (architect).

The working database has **21,702/23,933 (90.6781%)** with saved
research attempts, **2,231** awaiting a first attempt, **671** with
verified named employer evidence, **1,563** with broader verified
affiliation evidence, and **20,433** assessed for archival follow-up.
SQLite integrity and foreign-key checks passed. This checkpoint
has not changed the public site.

Continue from `batch1147-page237-opening.sqlite`, or replay the
following into a copy of the [page 236 release checkpoint](research_batch_1146_page236_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page237-opening_batch-1147_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1147_page237_opening.csv
```

The next batch continues with **42** first reviews on page 237. The
separately pre-existing Joseph M. Jourden case has an earlier attempt
and also requires individual follow-up.
