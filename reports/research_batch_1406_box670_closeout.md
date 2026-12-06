# Batch 1406: Box 670 documentary review

Checked all **14** Box 670 filings at `230/86/39/07` against the
[rendered index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=405),
printed page **405**, rows **28–41**. The two Theodore Ryan filings
remain separate and in the same possible-duplicate group.

## Findings

- **Theodore S. Ryan.** [William Convery's Aspen Historical Society
  research](https://assets.archiveaspen.org/assets/2025/03/Ski-Heil-Highland-Bavarian-Corporation-origin_by-William-J.-Convery_searchable-1.pdf#page=7)
  cites the ski developer's 1965 interview under the initialized
  name **Theodore S. Ryan**. The documented business was the
  **Highland-Bavarian Corporation**, active by fall 1936. The
  [National Register nomination](https://npgallery.nps.gov/GetAsset/4f3de46f-0d68-4c8a-a4a2-ffedbb96b06d#page=5)
  and [interview-based Ashcroft history](https://assets.archiveaspen.org/assets/2025/03/78.27.01-Memories-Worth-Saving-A-story-of-Ashcroft-CO-searchable-1.pdf#page=182)
  connect the developer to later OSS service. The nomination
  dates his departure from Aspen to 1941; that is not an OSS
  accession date. The initialized CAF-2 row is favored but not
  confirmed. The business affiliation is medium-confidence,
  limited to the initialized row, with neither an immediate nor
  a last-civilian-employer flag. The wartime records inspected
  use **Theodore Ryan** and lack the distinguishing initial.
- **Albert P. Ryavec.** The [1942 fraternity roster](https://saearchives.net/wp-content/uploads/2023/10/1942_Aug_the_record_Vol62_No3__.pdf#page=27)
  names him at Columbia; [Columbia College Today](https://www.college.columbia.edu/cct/archive/sites/cct/files/JanFeb2011_CCT.pdf#page=48)
  identifies his class as **1944**. The [March 1945 roster](https://saearchives.net/wp-content/uploads/2023/10/1945_Mar_the_record_Vol65_No1__.pdf#page=35)
  agrees privately on the protected field, rank and name and
  separately places him in the Army Specialized Training Program at
  the University of Chicago. These are student and military
  affiliations, not civilian jobs or dated OSS transitions. His
  August 1942 reserve record contains a broad bakery-production
  category, not a baker's exact title or named workplace.
- **Army comparisons.** Of **10** full fields, **4** agree on the
  name, **3** return different names, and **3** miss. The two
  shorter-field comparisons yielded one unrelated name and one
  miss. Dated full-field agreements cover William C. Ryan, William
  H. Ryan, Albert P. Ryavec and William L. Rye; two are Enlisted
  Reserve Corps entries, not activation dates. The other civilian
  categories describe household and hospitality service, repairs,
  and crossing watch or bridge tending. Robert L. Rybovich's literal
  name lead differs by one digit, and neither it nor the exact-field
  namesake was accepted. Joseph M. Rzonca's shorter field is not
  treated as an identity conflict or an official service number.

## Coverage

Saved **14** additional attempts: **4** identity review,
**4** temporal review, **3** archival review and **3** conflicts.
Added **11** affiliations. No printed fields, person links or
duplicate-group memberships changed. Four source records received
updates to their derived entity-resolution evidence field.

The staged checkpoint preserves **23,978** linked rows and
**23,931** profiles. Every profile has a documented attempt,
source inspection and archival assessment. It contains **44,338**
attempts, **16,228** citations and **9,466** distinct source documents.
The verified totals are unchanged: **816** named employers
(**3.4098%**) and **2,181** affiliations (**9.1137%**).
**11,660** profiles currently have requires-archival-review status.
See [all status and confidence counts](research_coverage.md).

Repeat imports, SQLite integrity and foreign keys, the automated
**200**-profile audit, and **21** browser tests passed. The full
Python suite ran **1,455** tests; the database-dependent skip passed
separately. The static build preserved all earlier routes and
verified **23,931** direct profiles, **10** legacy routes, and
**26,222** HTML files with no unresolved internal links. It
inventoried **55,650** external URLs; they were not all fetched.
The identifier audit found **0** unexpected matches in **26,294**
artifacts. The local manifest covers **67** assets
(**200,023,692** bytes), SHA-256:
`5a0a577d3cfcad207a3477fbaa086c928d99b69f68c115afc761fabbd44edfb8`.

This is staged research. The public Pages build stays at
[Batch 1403](release_batch_1403.md).

Replay onto a private copy of the Batch 1405 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box670-closeout_batch-1406_2026-12-05.json
```

Next: **Box 671**, **24** filings on printed pages **405–406**.
The [Roosevelt Library's Sachs papers finding aid](https://www.fdrlibrary.org/documents/356632/390886/findingaid_sachs.pdf/ab2a7ea0-a007-4d84-b339-a5588366a11f#page=2)
supplies additional education, employment, and government
appointments to compare against the existing profile. The
[Yale finding aid](https://ead-pdfs.library.yale.edu/4418.pdf#page=5)
and [1941 MoMA catalogue](https://www.moma.org/documents/moma_catalogue_1803_300190105.pdf#page=53)
provide concrete sources for extending Eero Saarinen's early
career and separating employers from collaborators and design
clients. No Box 671 records were imported in this batch.
