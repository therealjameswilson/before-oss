# Batch 1440: Box 704 documentary review

Visually checked **28** filings, Arthur Sherman through Gertrude M
Sheva, at `230/86/40/05`,
[p. 424 rows 4–31](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=424).
Printed rows and person memberships did not change. Evidence
annotations changed on **9** records; one of those also changed
its identity-link status. Keep the two initialized David Sherwood
and two initialized William Sherwood entries separate. Only
William F Sherwood has the printed `Br. Army` note.

## Documentary decisions

- **Irving H. Sherman.** The [employer biography](https://agbecker.us/biography/irving-h-sherman/)
  separates the 1926 sales appointment from election as vice
  president in **1935**. It reports an earlier job with an
  unnamed DuPont subsidiary and a Cornell degree; neither the
  parent company nor Cornell is assigned as an employer. The
  [employer's wartime account](https://agbecker.us/war-years-1940-to-1945/)
  supports Becker as the last documented civilian employer.
  [RG 226, Entry 210, WN#14753](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=120)
  provides an independent wartime subject-file link, not a
  separation or transfer order. The immediate affiliation and
  exact career breakpoint remain open.
- **Florence Janson Sherriff.** The [1944 Wesleyan faculty notice](https://archives.wesleyancollege.edu/files/original/caf1d9084c6143c3402acfbe4609593d.pdf#page=5)
  documents earlier Rockford College teaching and a dated
  appointment at Wesleyan College. The
  [December 1943 Episcopal periodical](https://digitalarchives.episcopalarchives.org/the_witness/pdf/1943_Watermarked/Witness_19431216.pdf#page=5)
  independently names her among the teachers at St. John's
  University in Shanghai. [Jinping Ma's Warwick dissertation](https://wrap.warwick.ac.uk/id/eprint/143621/1/WRAP_Theses_Ma_2019.pdf#page=160)
  identifies her earlier election to a committee office; this
  was not evidence of an employer. The OSS match remains
  probable. The February 1944 appointment is dated, but its
  place in her personal OSS chronology is not established.
- **Victor F. Sheronas.** The [1934 Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1934-03-march_0.pdf#page=38)
  lists the Moscow candidate under other personnel, not under
  a diplomatic title. The [Bullitt papers finding aid](https://ead-pdfs.library.yale.edu/4435.pdf#page=50)
  locates correspondence under the same name from 1934–42
  but does not establish a continuing posting or the match to
  the OSS filing. Preserve the qualified selection only.
- **Suzanne Shestople.** The original image on [p. 5 of the
  digitized liquidation file](https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-material-misc)
  lists her distinctive exact name under Field Photographic in a
  memo dated **November 2, 1945**. This supports the identity
  but no earlier employer, office, or initial OSS reporting date.
- **Army comparisons.** Seven of eight eligible exact fields
  matched full names; the Philip H Sherman exact field and the
  Arthur Sherman padded lead missed. **15** filings produced
  bounded literal leads, none saturated. The Army card establishes
  **Bowden Sherrod's May 1, 1942 intake** and a
  [petroleum-production occupation group](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174).
  Neither targeted searches nor the codebook supplied a named
  company. He is not counted in Oil Companies. The other six
  exact results document card events and civilian categories, not
  a workplace, school name, or OSS transfer.

## Coverage and QA

Added **28** saved reviews, **19** new affiliations, **20** new
claims (**9** high; **11** medium), **19** citations and **8**
distinct documents. Three existing affiliations and seven earlier
claims were revised in place. Re-imports left totals unchanged.
SQLite integrity, foreign keys and the automated **200-profile**
stratified audit passed. That is a structural and publication
audit, not a historical closeout for all 200 profiles.

Box 704 dispositions: **10** primary archival reviews, **8**
identity reviews, **6** temporal reviews, **2** documented earlier
affiliations, **1** occupation-only profile and **1** verified
employer. The full checkpoint contains **23,978** linked rows,
**23,930** profiles, **45,202** logged attempts, **17,010**
citations, **9,789** distinct documents and **11,166** primary
archival reviews. Verified named employers cover **825** profiles
(**3.4476%**) and verified affiliations cover **2,246** (**9.3857%**).
Linkage, attempt, initial source inspection and archival assessment
are each at **100%**; these do not mean that all cases have been
resolved. See [all confidence and status counts](research_coverage.md).

## Site and resume

The staged Pages build contains **26,301** HTML files
(**26,300** indexed routes plus 404); no earlier route was lost.
All **23,930** profiles match the **26** shards, all **11** legacy
redirects and all internal links resolve. **55,907** external URLs
were inventoried, not individually checked. The verifier matched
**67** assets (**206,232,870** bytes); the privacy audit found
no unexpected matches across **26,373** artifacts. Manifest SHA-256:
`52c6ddab1baa6941130e39c02d514a111e6a14e2fbd58b76ee9f9cadb90bbd58`.

All **1,576** Python tests and static type checking passed.
All **159** selected browser checks passed on desktop, phone
and tablet, including **30** axe accessibility checks.
Batch 1440 is staged, not deployed; the live
[Batch 1438 snapshot](release_batch_1438.md) and
[Oil Companies share page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were verified again.

Replay on a private copy of the Batch 1439 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box704-closeout_batch-1440_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 705](../research/box705-opening_2026-12-06.md), **20**
filings, starting with Shibutani's wartime research and Army
chronology and the two protected-field conflicts.
