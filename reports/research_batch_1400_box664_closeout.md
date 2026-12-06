# Batch 1400: Box 664 documentary review

Reviewed all **29** filings at `230/86/39/06` on
[printed p. 402](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=402),
rows **17–45**. Names, grades, box and location were checked against
renderings with the protected field omitted.

## Findings

- **Alvin Thomson Rowe Jr.** The [1942 State Department register](https://archive.org/stream/registercontaini1942unit/registercontaini1942unit_djvu.txt)
  matches the indexed Army inductee’s Virginia birth cohort and
  documents paid Foreign Service employment from **March 26, 1929**
  through his resignation on **August 11, 1942**. That was **41 days**
  before his documented Army entry, making State his last documented
  civilian employer. The **11** separately recorded assignments include
  Bluefields, Bogotá, Kobe, two dates for Shanghai and his final recorded
  posting in Managua. The [1936 register](https://archive.org/stream/registercontaini1936unit/registercontaini1936unit_djvu.txt)
  records earlier high-school teaching without naming the employing
  school. The indexed spelling remains intact and his immediate OSS
  predecessor is not established.
- **David Nelson Rowe.** The [Hoover finding aid](https://cdn.calisphere.org/data/13030/kd/kt3p3034kd/files/kt3p3034kd.pdf#page=3)
  dates his Princeton lectureship **1938–1943**, overlapping his 1941
  government assignments. The [contemporary contributor biography](https://d-nb.info/981104053/04#page=14)
  places his China appointment under the Coordinator of Information
  (COI). His last documented civilian employer remains Princeton;
  the COI assignment is shown as a qualified immediate affiliation,
  not a dated individual transfer. Degrees and the Rockefeller
  fellowship are distinct from employment.
- **Morton W. Royse.** His wartime first-person report dates entry to
  the Foreign Nationalities Branch in **April 1942**. The [NARA organizational history](https://www.archives.gov/research/guide-fed-records/groups/226.html#226.8)
  places that branch under COI at the time; it transferred into OSS
  on June 13. The earlier [Federal Writers’ Project editorial position](https://etd.auburn.edu/bitstream/handle/10415/3834/montford_hesper_ma_thesis_auetd_20130820.pdf?isAllowed=y&sequence=2#page=34)
  remains separate, with no inferred appointment end date.
- **Herbert Francis Roye.** A [1940 Virginia National Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2020/06/1940-Virginia-National-Guard-part-2-WM.pdf#page=49)
  names him as a sergeant in Headquarters Battery, 246th Coast Artillery,
  Richmond. The [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1958-pt1/pdf/GPO-CRECB-1958-pt1-7.pdf#page=106)
  matches the protected officer field and confirms the name expansion.
  Neither source identifies his last unit before OSS or a civilian employer.
- **Other Army comparisons.** The **11** exact eligible fields yielded
  **6** matching names, **4** disagreements and **1** miss. Two shorter
  fields used for comparison only missed. No civilian category is treated
  as a named employer. John W. Roward Jr.’s one-digit-off literal name lead
  remains unassigned; the exact field retrieves a different name. The
  earlier Wilmo Roy, Alexander Rozanoff and Stanley Rubini disputes remain
  visible. Joseph Rozman has three unbridged nominal Army leads. The late
  Sidney S. Rubenstein photograph and the tentative Josip Rubinic archival
  reference do not establish earlier jobs.

## Coverage and validation

Added **29** attempts and **34** new public affiliations; revised **2**
earlier affiliations in place. This batch added **1** public identity
conflict and **6** private leads and revised **5** existing identity
claims. Box dispositions: **10** archival review, **6** identity review,
**4** conflicts, **3** temporal review, **3** occupation only, **2**
documented prewar employer and **1** verified employer.

The checkpoint preserves **23,978** linked index rows and **23,931**
active profiles. All profiles have a recorded attempt, source inspection
and archival assessment, not necessarily a completed prehistory. There
are **44,203** attempts, **16,109** citations, **9,394** unique cited
documents and **718** possible duplicate groups. **814** profiles have a
verified employer (**3.4014%**), **2,171** have a verified affiliation
(**9.0719%**), and **11,720** explicitly require archival review. See the
[coverage report](research_coverage.md) for the status and confidence
distributions.

Employer-affiliation counts by claim tier: **93 confirmed**, **1,017 high**,
**399 medium**, **3 low**, **4 conflicting**, **1 unresolved**. Repeat
import, database integrity and foreign keys passed. All **29** public
profiles agree with SQLite. Printed fields, row-to-person links and
supersessions are unchanged. The automated **200**-profile audit passed.

The production build generated **26,206** routes under `/before-oss`. All
**23,931** profiles and **10** legacy redirects matched the static data.
Internal links passed; **55,588** external URLs were inventoried, not all
fetched. All **18** targeted browser tests passed on desktop, tablet and
phone. The Python suite ran **1,441** tests, including the one database-
dependent test that was skipped in the default suite and passed separately.
The production scan found zero unexpected full service numbers across
**26,278** files. The manifest verifies **67** assets and **199,186,961**
bytes; SHA-256: `dc8cb605890a502361ba8e083f48b4e1177871791520930969c9f5ca0a604228`.

This checkpoint is staged, not deployed. The [public site](https://therealjameswilson.github.io/before-oss/)
still serves independently verified Batch 1396 and the [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/).

Replay the approved bundle on a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box664-closeout_batch-1400_2026-12-05.json
```

Next: **Box 665**, **22** visually checked filings on printed p. **402**
row **46** and p. **403** rows **1–21**. Nine fields are eligible for
preliminary Army comparison, including four shorter fields used only as
leads. Four return agreeing names, five miss, and one field is shared;
the comparison alone does not establish identity or earlier work. The
[1946 State Department register](https://archive.org/stream/registercontaini1946unit/registercontaini1946unit_djvu.txt)
explicitly links Eryl J. Rudlin’s OSS and later State Department grade
and gives a pre-OSS London work and education chronology (printed p. 396).
It does not name the professor for whom she worked in 1932–1934 or the
employer for 1931 newspaper-syndicate work; do not fill either from inference.
