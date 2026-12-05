# Batch 1353: Box 617 documentary review

**December 5, 2026.** Reviewed all **23** Box 617 filings at location
230/86/38/07: [printed p. 376, rows 9–31](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=376).
Redacted page renders verified the box boundaries, both printed Pratt
name pairs, and Leland J. Prater's abbreviated note `Also in B`. No
original personnel jacket was opened or authenticated Catalog API
request made.

- **Leland J. Prater.** The [Journal of Forestry retirement notice](https://academic.oup.com/jof/article-pdf/65/2/137/63742358/jof_65_2_137.pdf#page=5)
  records his Forest Service entry at Berkeley, a subsequent Lake
  States posting, his 1940 promotion to senior photographer in
  Washington, and his later OSS photography. A [Forest Service publication](https://research.fs.usda.gov/download/treesearch/66445.pdf#page=82)
  credits 1942 photographs to him. The Forest Service is his last
  documented civilian employer before Army service. The entry card
  dates enlistment to **October 2, 1942**, after OSS existed; the exact
  transfer into OSS and civilian departure dates remain open. The
  University of California forestry degree is student history, not
  university employment; the campus and year are not specified.
- **Reno Prandini and Arnold L. Prange.** Exact protected matches
  document U.S. Army entry on **July 1, 1941** and **June 11, 1942**
  respectively, both before OSS existed. The Army codebook's
  shipping/receiving and sales-clerk categories are broad civilian
  occupations, not workplaces. Neither card proves an immediate
  pre-OSS unit.
- **Branko Praštalo.** [Toma Maštruko's account](https://hrcak.srce.hr/file/308367#page=2)
  names Praštalo as a sailor in the 1943 group recruited through the
  Yugoslav seafarers' club in New York. [Blaž Torkar's archival study](https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=113)
  separately establishes his presence with the Yugoslav Section at
  Bari by January 1944. The public claim is qualified and assigns no
  ship, employer, formal club membership, or personal transfer date.
- **Withheld leads and variants.** The [1943 Norwich Record letter](https://archives.norwich.edu/digital/api/collection/p16663coll2/id/15661/download#page=15)
  supplies a candidate for George Prentice, but the indexed name and
  rank do not establish that he was the Norwich graduate. Janusz
  Prądzyński's Polish military record is not assigned to indexed
  Sergeant Jan Pradzynski. Antonia and Antonio Pratt remain separate,
  as do George O. and George T. Pratt. Davis J. Pratt and William B.
  Prendergast produced no padded Army matches, nor did Philip P.
  Pratt's exact comparison.

Added **11** claims (**5 high**, **6 qualified medium**) with **27**
claim-to-source links. Batch dispositions: **19** archival reviews,
**2** temporal reviews, **1** occupation-only result and **1** verified
employer. The working database gained **1** verified employer profile
and **3** verified affiliation profiles. It holds **15,080** citations
to **8,856** distinct documents.

All **23,978** printed rows map to **23,932** active profiles with
documented source inspections and archival assessments. **802 (3.3512%)**
have verified employment or self-employment; **2,080 (8.6913%)** have a
verified affiliation. **12,144** remain in requires-archival-review
status. The [coverage report](research_coverage.md) distinguishes those
measures and gives the full confidence and status counts.

SQLite integrity, foreign keys, repeat import, frozen printed columns,
unchanged row-to-person mappings and targeted public projections passed.
The [200-profile audit](profile_audit.md) passed all seven checks. The
checkout passed **1,210** Python tests and the private-database test
passed separately. The 11 changed files passed the protected-number
scan. [Batch 1341](release_batch_1341.md) remains the live public release;
no site build or deployment was run for this research checkpoint.

Resume from the private `batch1353-box617-recheck.sqlite` checkpoint.
To reproduce it, import into a private copy of the Box 616 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box617-closeout_batch-1353_2026-12-05.json
```

Next: **Box 618**, **18** filings spanning printed p. 376, row 32
through p. 377, row 3.
