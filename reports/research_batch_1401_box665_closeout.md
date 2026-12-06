# Batch 1401: Box 665 documentary review

Reviewed all **22** filings at `230/86/39/06`: [printed p. 402](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=402),
row **46**, and [printed p. 403](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=403),
rows **1–21**. Checked names, grades, box and location against renderings
with the service-number column omitted. Also reviewed one cross-box
comparison, the John B. Rodd filing at Box 653, p. 396 row 46.

## Findings

- **Eryl J. Rudlin.** The [1946 State Department register](https://archive.org/stream/registercontaini1946unit/registercontaini1946unit_djvu.txt),
  p. **396**, names her as an OSS analyst and records the **P-3** grade
  at transfer to State, corroborating the index. It documents earlier
  education at Francis Holland School (London campus unspecified) and
  the London School of Economics. It separately records research work
  for the Indian delegation at the London Round Table Conference and
  three jobs for which the employer is unnamed: newspaper-syndicate
  advertising work, assistance to the social-work organizer of a boys’
  prison, and research for a professor. The last documented London job
  ends in **1934**; the register does not establish a job in the gap
  before her **1943** OSS service.
- **Merritt K. Ruddock.** [Broadcasting’s December 1941 notice](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-12-22-BC.pdf#page=18)
  names Ruddock at **WRNL** in Richmond and announces his new **Mutual
  Broadcasting System** role. The [June 1942 schedule](https://www.worldradiohistory.com/Archive-Radio-Guide/1942/Movie-Radio-Guide-1942-06-06.pdf#page=17)
  still lists him with Mutual. It does not give his payroll end date or
  prove a direct transition into OSS. The WRNL end date was removed:
  the December notice observed both roles, not a departure from the
  station. The trade notice is preferred over a later index’s **WRNI**
  spelling. Harvard is separately listed as education, not employment.
- **Jack Marlin Rudolph.** The [obituary](https://www.dignitymemorial.com/obituaries/springfield-il/jack-rudolph-11459637)
  documents Purdue chemical engineering studies followed by employment
  at Kimberly-Clark in Kimberly, Wisconsin. His postwar chemist and
  plant-engineer titles are not projected backward. A same-name Army
  card disagrees on birth cohort and birthplace and remains withheld.
- **Lucius O. Rucker Jr.** The [National Park Service account](https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm)
  places the career Army officer’s transfer from Fort Benning to OSS
  duties in **June 1942**. It does not identify the last regiment or
  the beginning of his posting.
- **John B. Rudd / John B. Rodd.** The two filings share a printed field
  but have different grades, spellings, boxes and locations. Both
  already carried conflict notes; their separate singleton review groups
  prevented discovery of the counterpart from the public profile.
  The review now links them reciprocally without merging either person
  or publishing any Army role for either filing.
- **Army comparisons.** Five exact eligible fields produced **4**
  name agreements and **1** miss; **4** shorter fields were checked
  only as comparison leads and all missed. The accepted cards date
  Army entry for Theobald Ruby, Joseph Rudas, Carl Ruder and Fritz
  Ruesch, not OSS entry. Three give only broad civilian categories;
  Ruby’s civilian **907** code remains uninterpreted because the
  inspected civilian guide does not substantiate that code.

## Coverage and validation

Added **23** attempts: **22** Box 665 profiles and the Box 653 counterpart.
Added **15** public affiliations, revised **4** existing affiliations in
place, and recorded **4** withheld leads. Box 665 dispositions: **11**
archival review, **4** temporal review, **2** identity review, **1** conflict,
**1** occupation only, **1** documented prewar employer, **1** verified
employer and **1** completed. The counterpart remains in conflict review.

The checkpoint preserves **23,978** linked rows and **23,931** active
profiles. Every profile has a documented attempt, source inspection and
archival assessment, not a complete prehistory. There are **44,226**
attempts, **16,130** citations and **9,406** distinct cited documents.
**814** profiles have verified employers (**3.4014%**), **2,172** have
verified affiliations (**9.0761%**), and **11,713** explicitly require
archival review. The two singleton review groups became one, for **717**
groups overall with no reduction in active people. The [coverage report](research_coverage.md)
gives the complete status and confidence distributions. Employer-affiliation
counts by tier remain **93 confirmed, 1,017 high, 399 medium, 3 low,
4 conflicting, 1 unresolved**.

Repeat import, SQLite integrity and foreign keys passed. All **23**
reviewed public projections matched SQLite. Printed fields, row-to-person
mappings and supersessions are unchanged. The automated **200**-profile
audit and all **18** targeted browser checks passed. The Python suite ran
**1,445** tests; the one database-dependent skip passed separately.

Astro built **26,209** routes under `/before-oss`. All **23,931** profiles
and **10** legacy routes matched public data. Internal links resolved;
**55,599** external URLs were inventoried, not all fetched. The production
scan found no unexpected full service numbers across **26,281** files.
The manifest verifies **67** assets (**199,312,426 bytes**); SHA-256:
`686179568eb5e919220bb9d9f173efda67bc866e58b5fe2ef5f3f4a330b8292e`.

This checkpoint is staged, not deployed. The [live site](https://therealjameswilson.github.io/before-oss/)
still serves independently verified Batch 1396, including the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).

Replay on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box665-closeout_batch-1401_2026-12-05.json
```

Next: **Box 666**, **28** visually checked filings at `230/86/39/07` across
printed p. **403**, rows **22–46**, and p. **404**, rows **1–3**. Of **14**
eligible field comparisons (including **6** shorter leads), **4** names
agree, **2** disagree on middle name, **3** disagree on the wider name,
and **5** miss. Preliminary documentary lead: the [Dartmouth alumni account](https://archive.dartmouthalumnimagazine.com/article/1993/9/1/deaths)
describes Scott Frederick Runkle’s schools and Army service before OSS;
the [Yale finding aid](https://hdl.handle.net/10079/fa/mssa.ms.1871)
provides a wartime identity anchor for Richard Ruggles.
