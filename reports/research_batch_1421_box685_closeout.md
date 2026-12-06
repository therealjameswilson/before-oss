# Batch 1421: Box 685 documentary review

Visually checked all **18** Box 685 filings at `230/86/40/02`:
[printed p. 413, rows 28–45](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=413).
This begins with Robert J. Schmitz and ends with John E. Schneider.
There are no printed notes. Joseph W. Schneider on row 46 is in
Box 686. No source row, printed field, or profile membership changed.

## Documentary decisions

- **Robert J. Schmitz.** A [contemporary OSS report](https://digitalcollections.hoover.org/objects/73269/oss-board-of-officers-report-on-arrival-at-naples)
  distinguishes Army entry in **October 1942**, Infantry OCS
  commissioning in **June 1943**, and OSS assignment on **June 23,
  1943**. Retained the immediate military affiliation and its stable
  identifiers. The October date now belongs only to broad Army entry,
  not the start of OCS; June 23 is not asserted as the exact school
  graduation date. No civilian employer is identified. The current
  Hoover item record is available, but its underlying report did not
  expose public page images in this review, so the original report
  citation retains its earlier inspection date.
- **Stefan Schnabel.** His [obituary](https://www.independent.co.uk/arts-entertainment/obituary-stefan-schnabel-1082825.html)
  places him with the Old Vic from **1933**, and the
  [National Portrait Gallery](https://www.npg.org.uk/collections/search/portrait/mw144811/The-cast-of-As-You-Like-It)
  identifies him in the **1936–37** cast of *As You Like It*. The
  [Broadway League's opening-night cast](https://www.ibdb.com/broadway-production/glamour-preferred-1033)
  records him as Nicholas Jorga on **November 15, 1940**. The
  [AFI catalogue](https://catalog.afi.com/Film/27290-JOURNEY-INTO-FEAR)
  credits him as the Purser in *Journey into Fear* and distinguishes
  early-1942 principal production from later filming and February
  1943 release. It does not date his individual filming. The film
  credit is qualified and not assigned definitely to the pre-OSS
  period. Neither the Booth Theatre venue nor the names of the producer
  and film companies establish a payroll employer. The 1943 and 1944
  Broadway credits remain context, not pre-OSS claims; the established
  Mercury Theatre affiliation stays separate.
- **William G. Schneeflock.** The
  [Eugene recruiting notice](https://oregonnews.uoregon.edu/lccn/sn85042472/1942-10-23/ed-1/seq-2/)
  is dated **October 23, 1942**, not an enlistment or duty order.
  The literal Army lead is from the same week and is compatible with
  the newspaper name, but there is no protected or signed link to the
  OSS second lieutenant. The mechanic-recruit observation stays
  qualified. The undated commission and the literal lead's civilian
  category are not attributed to the indexed person. The newspaper
  citation retains its earlier inspection date.
- **Army and common-name checks.** Of **eight** exact field
  comparisons, **six** agree and **two** miss. The **three** shorter
  padded comparisons are discovery checks only and all miss. The two
  Schmitz filings stay separate: the official personnel report is
  Robert's, and the exact reserve card is William's. Three of the six
  Army cards are reserve intake, not activation. **Five** decoded
  occupational groups do not name an employer. Henry and Harold
  Schneider have **17** and **11** unbridged literal candidates,
  respectively. John E. Schneider's unique protected comparison,
  not his common name, singles out a reserve record from **18**
  literal leads. Herbert M. Schnall and Jerome C. Schneider are not
  assigned careers from the missed full fields.

## Coverage and validation

Added **18** attempts, **15** affiliations, **15** claims, and
**17** citation records; revised two existing affiliations and
two associated claims. Box outcomes are **7** identity reviews,
**5** temporal reviews, **3** occupation-only observations, and
**3** primary archival-review dispositions.

All **23,978** source rows remain linked to **23,930** active
profiles. All active profiles have a research attempt, source
inspection, and archival assessment. These metrics do not establish
a full prehistory for every person. SQLite records **44,710** attempts,
**16,555** citations, and **9,606** unique source documents.
Verified coverage is **819** named employers (**3.4225%**) and
**2,211** affiliations (**9.2394%**). **11,477** profiles have
primary archival-review status.
[Exact status and confidence counts](research_coverage.md).

SQLite integrity, foreign keys, and the 200-profile automated
audit passed. The bundle replay kept one new attempt per filing
and did not replace or lose any printed rows or person mappings.

The staged `/before-oss` build produced **26,264** HTML routes,
with none lost. It retains **23,930** direct profiles in **26**
shards and **11** former-profile redirects. The new routes are
the Old Vic Company and a source-register page. All internal
links resolve. **55,763** external targets were inventoried,
not all fetched. All **67** manifest assets matched
(**202,734,664** bytes); SHA-256:
`9d062c444435c2a2c41e51c1ab53244e7709e1695f422d9891465c6ce60492fa`.
The protected-identifier audit found no unexpected matches in
**26,336** public artifacts. The live site is still
[Batch 1417](release_batch_1417.md).

The Python suite ran **1,501** tests with one checkpoint-dependent
skip; that test passed separately against the populated database.
All **78** staged browser tests passed across desktop, phone and
tablet: **9** Box 685, **33** core, **6** analysis, and **30** axe
accessibility checks.

Replay on a private copy of the Batch 1420 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box685-closeout_batch-1421_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 686](../research/box686-opening_2026-12-06.md), **29**
printed filings on pp. **412–414**, including the preserved
Schexnayder variant on p. 412.
