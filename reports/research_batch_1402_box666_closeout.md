# Batch 1402: Box 666 documentary review

Reviewed all **28** filings at `230/86/39/07`:
[printed p. 403](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=403),
rows **22–46**, and [printed p. 404](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=404),
rows **1–3**. Checked names, grades, box and location with the service
number column excluded from the research renderings.

## Findings

- **Stefan Jean Rundt.** [Broadcasting, June 30, 1941](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-06-30-BC.pdf#page=18)
  places him on **NBC’s listening staff** in Bellmore, New York. [Colin
  Burke’s study](https://userpages.umbc.edu/~burke/whatossblack.pdf#page=14)
  corroborates the NBC-era work and reports earlier international banking,
  but names no bank. The sources do not establish NBC as his final
  civilian employer, and a proposed COI role was not an appointment.
  His uncommon name and independently documented wartime career support
  the NBC claim. The misaligned exact Army field is still shown under
  Evidence conflicts; no occupation or intake date is assigned from the
  one-digit-different name lead.
- **Osborne Romeo Rumph.** The [1949 Official Army Register](https://archive.org/details/officialarmyregi1949unit/page/n952/mode/1up)
  records enlisted service from **1935 to 1942** and warrant service
  from **May to September 1942** before wartime commissions. It identifies
  him as a wartime major, consistent with the filing; the [Congressional
  Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7-1.pdf#page=76)
  corroborates the name and grade. His civilian employer and the unit
  immediately before OSS are not established. The shorter indexed
  identifier is not treated as a verified match.
- **Scott Frederick Runkle.** [Dartmouth’s memorial](https://archive.dartmouthalumnimagazine.com/article/1993/9/1/deaths)
  identifies **Culver Military Academy**, **Dartmouth** and studies
  at the **Sorbonne**. [Columbia’s Reid Hall record](https://reidhall.globalcenters.columbia.edu/content/wartime-refuge-1939-1947)
  additionally documents **1936–1937** study at **Sciences Po**, whose
  historical name was École libre des sciences politiques. These are
  student affiliations, not employment. The contemporary Army captain
  listing and the 1945 OSS order do not give the date he left Bradley’s
  staff; the previously inferred end year is removed.
- **Richard Francis Ruggles.** [Yale’s institutional obituary](https://economics.yale.edu/news/010323/richard-ruggles-noted-economic-statistician-dies)
  dates his three Harvard degrees to **1939, 1941 and 1942** and places
  OSS after the doctorate. His documented **1946** Harvard
  instructorship is not attributed to his pre-OSS career.
- **Melville J. Ruggles.** An [April 1942 byline](https://www.jstor.org/stable/125198)
  documents authorship about Soviet industry, not a payroll employer.
  The unusually named Navy lieutenant remains a probable, not verified,
  identity match.
- **Army comparisons.** Of **8** exact eligibility checks, **4** names
  agree, **1** differs on the middle initial, and **3** differ materially
  on the name. Of **6** shorter comparison-only checks, **1** differs on
  the middle initial and **5** miss. The accepted entries document Army
  intake for George Ruff, Vito Ruggiero, Donald Rundquist and Arthur
  Ruozzi. Their civilian codes describe, respectively, student status,
  packaging work, general mechanic or repair work, and driving. They name
  no school, shop, factory or employer.

## Coverage and validation

Added **28** attempts and **15** public affiliations; revised **2**
affiliations in place and recorded **4** withheld leads. Box 666 now has
**16** awaiting archival review, **5** in temporal review, **3** in
conflict review, **2** completed, **1** occupation only and **1**
documented prewar employer. This is a bounded documentary review, not
inspection of all 28 personnel jackets.

The checkpoint retains **23,978** linked rows and **23,931** active
profiles, all with a logged attempt, source inspection and archival
assessment. It has **44,254** attempts, **16,155** citations and
**9,418** distinct cited documents. Verified named employers: **815**
(**3.4056%**); verified affiliations: **2,175** (**9.0886%**);
explicitly requiring archival review: **11,708**. See the
[coverage report](research_coverage.md) for all status and confidence
counts. No new source rows, identity merges or group assignments.

SQLite integrity and foreign keys, repeat import and the automated
**200**-profile audit passed. The Python suite ran **1,445** tests;
the one database-dependent skip passed separately. All **28** staged
profiles matched SQLite. A comparison to Batch 1401 preserved
all source fields, row-to-person mappings, duplicate groups and
supersessions, as well as every existing static route.
All **51** browser checks passed across desktop, phone and tablet:
**21** profile checks and **30** axe accessibility checks.

The build under `/before-oss` generated **26,210** pages and checked
all **23,931** profiles plus **10** former profile URLs. All internal
links resolved; **55,608** distinct external URLs were inventoried,
not all fetched. The privacy scan found **0** unexpected matches across
**26,282** files. The staged manifest verifies **67** assets
(**199,476,594** bytes), SHA-256
`b1de2252eeb506371adf8250e4086b32a41958989f60db72d9cb7a4a8f7e255e`.

The [live site](https://therealjameswilson.github.io/before-oss/) and
[oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
still serve independently verified **Batch 1396**. This checkpoint
has not been deployed.

Replay into a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box666-closeout_batch-1402_2026-12-05.json
```

Next: **Box 667**, **20** filings on printed p. **404**, rows **4–22**
and **25**, visually checked against the original page. A [September
1942 trade notice](https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1942-09.pdf#page=18)
names Louis Ruppel’s earlier Chicago newspaper role and his announced
move to Crowell-Collier. A [1963 notice](https://www.digifind-it.com/summit/DATA/newspapers/herald/1963/1963-01-24.pdf#page=5)
uses **Home Life Insurance** for Robert F. Rushin where the prior
research cites **Home Insurance**; verify the corporate name and
employment dates before changing his profile. The separately indexed
Arthur J. Russ Jr. and Arthur J. Russell Jr. must not be linked on name
similarity alone. The first Army pass yielded **4** exact-field/name
agreements, **1** middle-initial disagreement, and **1** name
conflict. Of **4** shorter comparison fields, **1** has a nominal
agreement that still needs verification and **3** miss. No Box 667
outcomes have been imported.
