# Batch 1394: Box 658 documentary review

Reviewed **17** Box 658 filings at archival location `230/86/39/05`
on [printed p. 399 of the NARA index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=399),
rows **12–22 and 25–30**. The two intervening Roosevelt entries,
Archibald B. and James F., are Box 243 and were not counted here.

## Findings

- **Kermit Roosevelt Jr.** The [January–July 1942 Caltech catalog](https://campuspubs.library.caltech.edu/83/01/1942.pdf#page=34)
  documents a **Harvard University** history assistantship in **1937–1939**,
  a **Caltech** history instructorship from **1939**, and a **Huntington
  Library** Assistant in Research appointment from **1940**. It does
  not substantiate the old 1941 Caltech end date. Huntington is a
  documented institutional role, not independently proven payroll
  employment. A later [Los Angeles Times obituary](https://www.latimes.com/archives/la-xpm-2000-jun-11-me-39909-story.html)
  instead places him at Harvard when recruited. No later Harvard
  appointment record was located, so the profile retains this
  discrepancy and no longer identifies Caltech as the immediate
  predecessor or last civilian employer.
- **Quentin Roosevelt.** A [July 18, 1941 photograph caption](https://docs.daviecountync.gov/weblink/1/edoc/122032/07-July-Mocksville%20Enterprise.pdf#page=19)
  names the recently graduated second lieutenant with the **33d Field
  Artillery at Fort Devens**. The [Library of Congress account](https://www.loc.gov/collections/naxi-manuscripts/articles-and-essays/quentin-roosevelt/)
  supports the Harvard-to-Army chronology. His later [named OSS records](https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-210.pdf)
  are distinct. The caption does not establish the exact unit subtype
  or show that this was his last Army assignment before OSS.
- **Elmo Roper.** A [September 1941 federal bulletin](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-008eb0c3ba581297b9bd36ebe60171c7/html/GOVPUB-PR32_400-008eb0c3ba581297b9bd36ebe60171c7.htm)
  lists him as an **Office of Production Management** Purchases
  Division consultant. The [1942 OEM handbook](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=71)
  names him Deputy **Coordinator of Information**. The [official
  war report](https://www.governmentattic.org/58docs/WarRptOSSvolI_1947_1976.pdf#page=52)
  records a loan to the **Office of Facts and Figures** after that
  agency was created in October 1941. A [Treasury memorandum](https://fraser.stlouisfed.org/docs/historical/morgenthau/morgenthau-diaries-0952.pdf#page=37)
  credits his firm with Fortune survey work. That private work is now
  shown separately, without claiming that Fortune employed him or
  that the firm was his direct predecessor to OSS. The exact sequence
  or overlap of these federal roles and any personal transfer into
  formal OSS remain open.
- **Name and Army evidence.** Four Army cards agree on the exact
  nonshared fields and names. William R. Roof’s February 1941 card
  gives a broad driver category without identifying an employer.
  Robert K. Roodvoets, Frank M. Rooney and August Rooseboom have later
  intake dates and a student, accounting or textile manufacturing
  category, respectively. No school or workplace was inferred.
  The John R. Rondeau and George R. Rook field conflicts remain open.
  The Army corpus contains an **Emmett E. Rohrbaugh** card already
  linked to the separate Box 657 filing. The unnumbered **Emmett
  Roorbach** row remains separate; its job is not inferred from the
  similar name. Six low-confidence identity leads are private only.

## Coverage and validation

Added **17** research attempts and **14** net public affiliations and
claims, plus **6** low-confidence private identity leads. The prior
Kermit and Elmo predecessor claims were revised under their existing
IDs. Box dispositions: **5** identity review, **5** temporal review,
**3** archival review, **2** conflicts, **1** occupation-only,
and **1** verified-employer. The temporal-review status for Kermit
coexists with verified earlier named employment.

The working checkpoint has **23,978 / 23,978** linked printed rows
and **23,931** active profiles with documented attempts, source
inspections, and archival assessments. The ledger has **44,049**
attempt records, **15,981** citations, and **9,324** distinct cited
source documents. There are **813** verified named employers
(**3.3973%**) and **2,160** verified affiliations (**9.0259%**).
**11,800** profiles are specifically marked for archival review.
See [coverage](research_coverage.md) for the full confidence and
disposition breakdown.

Repeat import, SQLite integrity and foreign keys passed. Printed
fields, row-to-person mappings and redirects were unchanged. The
implemented **200**-profile audit checks and all **17** cohort
projections passed. Verified **67** assets (**198,006,854 bytes**).
No unexpected full service identifiers were found in **69** artifacts.
Manifest SHA-256:
`ed56ee620efbb5ff70839cda7523846305ac77be7d41e07ceea594c786cc6416`.

The Astro build produced **26,193** routes under `/before-oss`. All
**23,931** profiles and **10** legacy redirects matched the static
projection, and all internal links resolved. The **55,538** external
links were inventoried, not all re-fetched. The Python suite ran
**1,416** tests; the one ingestion-dependent case passed separately.
All **12** targeted browser checks passed on desktop, phone and
tablet, covering corrected pathways and the earlier Romney and
Rogne regressions.

This is a staged checkpoint. The
[public website](https://therealjameswilson.github.io/before-oss/)
remains on Batch 1389; the Box 658 changes are not deployed.

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box658-closeout_batch-1394_2026-12-05.json
```

Next: **Box 659**, **23** visually checked filings. The box begins
on p. **399**, rows **31–46**, and ends on p. **400**, rows **1–7**,
at location `230/86/39/06`.
