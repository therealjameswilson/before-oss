# Batch 1354: Box 618 documentary review

**December 5, 2026.** Reviewed **18** filings at location 230/86/38/07:
[printed p. 376, rows 32–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=376)
and [p. 377, rows 1–3](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=377).
Redacted PDF crops confirmed the box boundary and the literal notes
`Extract fr`, `Refer to` and `Also 016`. No original personnel jacket
was opened or authenticated Catalog API request made.

- **Walter Pretzat.** [Carnegie's alumni magazine](https://iiif.library.cmu.edu/file/ALU_1941_026_004_06001941/ALU_1941_026_004_06001941.pdf#page=12)
  credits him with design and composition on *Behind the Type*, a
  Department of Printing student project begun in fall 1939 and
  published in 1941. The [Yale finding aid](https://ead-pdfs.library.yale.edu/2768.pdf#page=64)
  indexes his wartime Army Specialized Training Program transcript.
  Neither source documents employment. The Carnegie affiliation is
  verified; the exact Yale course, dates and sequence relative to
  OSS remain open.
- **Julio Prester.** [Toma Maštruko](https://hrcak.srce.hr/file/308367#page=2)
  identifies Julije Prester as a radiotelegraphist in the 1943 group
  recruited through the Yugoslav seafarers' club. [Blaž Torkar](https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=126)
  cites a June 1944 OSS record naming Julio Prester, independently of
  the personnel index. The rare name and overlapping wartime context
  support the variant. His earlier employer, ship and precise
  recruitment date are still unknown. Hoover's Persico Papers give
  a specific follow-up target, Box 4; the folder was not inspected.
- **Army evidence.** Exact protected-field and name matches date
  John E. Preston's enlistment to **March 4, 1943**; Samuel J. Prete's
  to **July 5, 1943**; and Walter Pretzat's to **February 15, 1943**.
  All postdate OSS formation, so none is treated as an individual OSS
  transfer. The visually checked civilian categories are students,
  lawyers and judges, and managers and officials not elsewhere
  classified. They do not identify a school, employer, or precise
  pre-service job. Howard V. Prenzel's protected-field match remains
  a name conflict. No separate field evidence resolved Theodore R.
  Press, Van W. Pressley, Howard J. Preston, or Thomas G. Presutti.
- **Withheld lead.** A plausible broadcast trade-press employment
  lead lacks corroborating evidence linking it to the indexed
  person. Citations and reasons were retained for private review
  and explicitly tested for exclusion from public profiles.

Added **9 public-eligible claims** (**1 high**, **8 qualified medium**)
and **1 withheld low-confidence lead**, with **27** claim-to-source
links. Batch dispositions: **12** archival reviews, **3** temporal
reviews, **1** identity review, **1** occupation-only result and **1**
retained conflict. The database holds **15,096** citations to **8,864**
distinct documents. It gained **1** verified affiliation profile and
no verified employer profile.

All **23,978** printed rows map to **23,932** active profiles with
documented source inspections and archival assessments. **802 (3.3512%)**
have verified employment or self-employment; **2,081 (8.6955%)** have a
verified affiliation; **12,139** remain in requires-archival-review
status. The [coverage report](research_coverage.md) gives full status
and confidence counts.

SQLite integrity, foreign keys, idempotent import, frozen source fields,
unchanged mappings, and targeted public projections passed. The
[200-profile audit](profile_audit.md) passed all seven checks. **1,215**
Python tests passed in the checkout and the private-database test passed
separately. All 11 changed files passed the protected-number scan. The
[public release](release_batch_1341.md) remains Batch 1341; no build
or deployment was run for this research checkpoint.

Resume from the private `batch1354-box618-recheck.sqlite` checkpoint,
or reproduce it by importing the evidence into a copy of the Box 617
database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box618-closeout_batch-1354_2026-12-05.json
```

Next: **Box 619**, **26** filings within printed p. 377, rows 4–33.
