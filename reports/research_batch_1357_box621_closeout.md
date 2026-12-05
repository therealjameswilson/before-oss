# Batch 1357: Box 621 documentary review

Reviewed all **23** filings in Box 621, printed page **378**, rows **2–24**,
at **230/86/38/07**. The name/rank and box/notes columns were independently
inspected in rendered crops of the official index. The adjacent Box 620
and 622 rows were excluded. The index prints **Netherla**, **Also in B**,
and **see fold**; none was expanded by inference.

## Findings and withheld attributions

- **Herbert V. Prochnow:** The [September 1925 trade notice](https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19250912.pdf#page=14)
  places him at Union Trust Company. The [March 1930 trade report](https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19300322.pdf#page=29)
  explicitly names his prior title as advertising manager and places
  him at First National Bank of Chicago. Both pages were checked
  visually. The earlier Chicago bank is separate from the similarly
  named Washington institution. The existing July 1942 assistant
  vice president claim keeps its ID and gains the earlier context;
  neither employer is asserted to be the direct OSS predecessor.
- **Katharine Pringle (Katharine Douglas Massel):** The
  [Society of Woman Geographers interview catalogue](https://iswg.org/about/oral-histories/)
  reports the 1931 Berkeley political-science degree. The
  [Robert Pringle interview](https://adst.org/OH%20TOCs/Pringle.Robert.pdf#page=5)
  independently corroborates Berkeley attendance and places Time
  before OWI. Education is a qualified student affiliation. The
  available accounts do not sequence all three magazine affiliations
  or establish a direct OWI-to-OSS transfer.
- **Army:** Eight distinct exact protected-field matches were verified
  against the pinned NARA bulk release, including surname/given-name
  agreement without a corroborating initial on three cards. Russell
  Primeaux's December 1940 entry precedes COI and OSS. The other seven
  dates do not establish sequence relative to individual OSS orders.
  Seven categories were checked against rendered NARA codebook images
  170, 171, 173 and 174. There is no employer claim from any code and
  no civilian category published for Glen Pringle's non-interpreted
  field. Wayne Pritchard's exact Army comparison returned no hit.
- **Spelling clusters:** Edgar Pritchard shares a protected officer
  field with Edgar Prichard; the Box 620 citation does not establish
  the status of the Box 621 jacket. Nancy's matching given name and
  initial and the parallel filing sequence have no matching protected
  field. Neither pair was merged, and no Box 620 career was copied
  onto a Box 621 profile.
- **Unlinked leads:** An exact full indexed name is not a second
  identifier. The [Duluth geography chair](https://www.clarku.edu/departments/geography/www-content/blogs.dir/5/files/sites/44/2018/10/Monadnock.1936.Vol10.No2_.May_.pdf#page=3),
  the [wartime film writer](https://upload.wikimedia.org/wikipedia/commons/0/0d/American_cinematographer._%28Vol._25%2C_1944%29_%28IA_americancinemato25unse%29.pdf#page=96),
  and the [Minnesota land-clerk oath entry](https://www.lrl.mn.gov/archive/sos/cards/pdf/oaths_of_office_0001646406.pdf)
  remain candidates for George H. Primmer, James P. Prindle and
  George K. Pritchard respectively, not accepted profile claims.
  [NASA](https://www.nasa.gov/wp-content/uploads/2015/02/afjan2017r1.pdf#page=7)
  places Nick Prioletti's aviation center employment after his 1944
  Army discharge; its relation to his first OSS posting is unproved.

## Checkpoint and QA

Imported **17** new claims (**2 high**, **15 qualified medium**) and
revised **1 high** claim in place. The bundle has **45** claim-source
links, **44** new to this database. Added **23** documented attempts.
Batch outcomes: **9** archival review, **8** temporal review,
**3** identity review, **2** previously documented employers retained,
and **1** conflict retained.

Working coverage: **23,978** immutable printed rows; **23,932** active
profiles, all with a documented inspection and an archival assessment;
**802 (3.3512%)** have verified employment or self-employment;
**2,085 (8.7122%)** have a verified affiliation; **12,112** retain
requires-archival-review status. The database records **15,156**
citations to **8,897** distinct source documents. The
[coverage report](research_coverage.md) gives status and confidence
counts. Source-inspection coverage is not completed historical research.

SQLite integrity and foreign keys passed. Re-import produced no duplicate
records. Printed rows, source mappings, review flags and supersessions
were unchanged; the importer refreshed existing identity-evidence
annotations on ten Box 621 rows and their links. The focused public
projection checks and all seven checks in the
[200-profile audit](profile_audit.md) passed. **1,230** tests passed
in the checkout; the skipped private-database fixture passed separately.
The public Batch 1341 site was not rebuilt or redeployed.

Resume from the private checkpoint `batch1357-box621-recheck.sqlite`.
To reproduce it, import the versioned bundle into a private copy of
the Box 620 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box621-closeout_batch-1357_2026-12-05.json
```

Next: **Box 622**, **23** filings on printed p. 378, rows 25–46,
and p. 379, row 1.
