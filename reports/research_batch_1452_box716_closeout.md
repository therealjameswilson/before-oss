# Batch 1452: Box 716 documentary review

Reviewed **37** filings at `230/86/40/07`:
[p. 426, row 32](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=426),
[p. 430, rows 28–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=430)
and [p. 431, rows 1–17](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=431).
Retained the interleaved Siaholm filing and clipped `?move t`,
`R. Norw`, and `Norwegi` notes. Bidirectional checks found no changes
to raw or normalized source-row fields or row-to-person membership.

## Historical decisions

- **Selby Millmore Skinner:** The visually inspected [July 1932
  Arizona State Teachers College catalog](https://d1rbsgppyrdqq4.cloudfront.net/prism/s3fs-public/c138/ASU_General_Catalog_1932-1933_pp_1-194.pdf#page=16)
  lists earlier physical-science teaching at Canton Christian
  College, two years as a Caltech graduate assistant, and a
  1932 physical-sciences instructorship at Tempe. The archive
  [CaltechTHESIS record](https://thesis.caltech.edu/16931/) dates
  his doctorate to 1933, not the catalog's 1932. Retain both
  dates without claiming which administrative event explains
  the difference. The Chicago student recollection supplies
  a teaching lead, not a dated appointment or last employer.
- **Einar Skinnarland:** The [museum biography](https://www.industriarven.no/en/mannen-de-sendte-hjem-igjen/)
  places Møsvatn work before the 1940 invasion, enrolment in
  the British SOE's Norwegian company in March 1942, and
  *Mårvatn* work after returning to Norway. Removed Mårvatn
  from the immediate-OSS slot and withheld the work end date.
  The [wartime radio register](https://www.krigsradioregisteret.no/radiooperatorer/einar-skinnarland/)
  names Norsk Hydro at Vemork; this does not identify the
  legal employer at either dam. Neither source establishes
  the date of the indexed OSS role.
- **Youri Skarzynski:** The [OSS memorandum](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=158)
  confirms wartime civilian status, not the preceding
  assignment. The [scholarly account](https://www.ijors.net/issue11_2_2022/articles/stotland.html)
  states an intention to join the French Army, not documented
  enlistment. Retained as a private lead and removed the public
  immediate French Army assignment; earlier civilian work
  remains unverified.
- **Hans H Skabo:** The [1922 yearbook](https://indianamemory.contentdm.oclc.org/digital/collection/p15078coll21/id/87104/)
  and [1938 portrait roster](https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-Indiana-1938-Part-1-of-2-wm.pdf#page=18)
  place him separately as a first lieutenant in Company C,
  113th Engineers, and a Corps of Engineers lieutenant
  colonel on headquarters staff. The portrait is not the
  signal officer shown in a different column. The records
  do not prove uninterrupted duty or civilian employment.
- **Sivy, Skerpan and Skidelsky:** The [Carnegie class record](https://iiif.library.cmu.edu/file/TAR_1943_37_05_06221943/TAR_1943_37_05_06221943.pdf#page=4)
  and [wartime alumni report](https://iiif.library.cmu.edu/file/ALU_1945_030_003_03001945/ALU_1945_030_003_03001945.pdf#page=15)
  distinguish Michael W Sivy's education and Army orientation
  posting from the civilian beverage-production code.
  Alfred A Skerpan's [March 1942 book review](https://www.journals.uchicago.edu/toc/jmh/1942/14/1)
  documents scholarly writing, not University of Chicago
  employment. Syracuse's [1966 exhibition catalog](https://museum.syr.edu/wp-content/uploads/2013/02/1966-Zoltan-Sepeshy-Forty-Years-of-his-Work.pdf#page=15)
  supports Sibilla Skidelsky's dated Washington Post review.
  The New York Sun byline remains a qualified publishing
  affiliation, not a proven staff job. No new wartime
  identifier lifts the overall Skidelsky match above probable.
- **Protected Army review:** **13** nonshared exact fields
  (nine name agreements, two documented spelling or given-name
  discrepancies, and two misses) and **2** shared-field
  comparisons. Neither conflicting Skjolsvik/Skgolsvik
  filing inherits the incompatible card. Christ Skiriotis's
  1946 card postdates formal OSS, so no earlier occupation or
  assignment is inferred. Five civilian codebook images were
  visually checked. Seventeen filings produced literal-name
  leads; those alone were not used to assign careers.

## Coverage and reproducibility

Added **37** attempts, **29** affiliations, **30** claims
(**17** high, **12** medium and **1** conflicting), and **3**
organizations. The prior French Army claim moved from high to
withheld low confidence; the Mårvatn role became qualified.
Reimport did not increase the totals. SQLite integrity,
foreign keys and the 200-profile automated audit passed.

Box 716 dispositions: **13** temporal reviews, **11** identity
reviews, **8** primary archival reviews, **2** occupation-only
findings, **2** conflicts and **1** documented earlier employer
finding. Cumulative: **45,510** attempts, **17,327** citations
and **9,906** distinct source documents. **826** people
(**3.4517%**) have a verified named employer; **2,255**
(**9.4233%**) have a verified affiliation. **10,984** are
flagged for primary archival review. All **23,978** index
rows are linked and all **23,930** active profiles have an
attempt, source inspection and archival assessment. Those
checks do not establish completed research for everyone.

Replay on a private copy of the audited Batch 1451 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box716-closeout_batch-1452_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 717](../research/box717-opening_2026-12-06.md), **17** filings.
