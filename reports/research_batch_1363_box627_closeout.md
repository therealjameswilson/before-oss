# Batch 1363: Box 627 documentary review

Reviewed **21** personnel filings at **230/86/39/01**, printed p. **381**,
rows **8–18** and **20–29**. Rendered images confirmed the name and grade
columns and the literal notes `Also 337` and `French`. Row **19**, a
separate Jean Y Quentel filing, belongs to **Box 628** and was not changed.
No agreeing Richard Quay name was found in the indexed Box 337 fields;
the cross-reference is not expanded or used to merge the civilian and
major filings. The two Elene Queen first names do not resolve the
different middles or personnel grades.

## Findings

- **Glenford Quick.** The [Army enlistment file](https://catalog.archives.gov/id/1263923)
  matches the indexed name and exact, nonshared private identifier.
  Entry on **3 December 1940** predates COI and OSS. This supports
  earlier U.S. Army service, not the first wartime unit, direct transfer,
  civilian occupation or employer.
- **Emil J. Quayle and Vincent J. Quercia.** Matched Army records show
  **27 July 1943** and **23 April 1943** entries, respectively; the
  original OSS start dates are not established. The [Army codebook,
  image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
  records the draftsmen category for Quayle and [image 175](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=175)
  the nonspecific automobile-manufacturing category for Quercia. Neither
  establishes a precise role or names a firm. John P. Quertermous's
  matched card is dated June 1946 and supplies no earlier chronology.
  Thomas W. Quaife's unconfirmed padded-field lead is likewise after
  OSS. Three exact-field name conflicts remain unresolved; no roles
  or dates have been attributed from them.
- **Edmund P. Quereau.** The University of Texas [1929](https://www.utsystem.edu/sites/default/files/offices/board-of-regents/board-meetings/board-minutes/1929minutes.pdf)
  and [1931](https://www.utsystem.edu/sites/default/files/offices/board-of-regents/board-meetings/board-minutes/1931minutes.pdf#page=95)
  Board of Regents minutes corroborate Edmund Packard Quereau's
  education. In the 1931 minutes, printed p. 449 (image 95), the master
  of arts list supplies the graduate's full name, not a teaching
  appointment. The [San Antonio Express-News obituary](https://www.legacy.com/us/obituaries/sanantonio/name/edmund-quereau-obituary?id=7157710)
  describes French teaching at Texas, doctoral study at Chicago, and
  Army Signal Security Service before OSS. It does not establish
  a direct transfer or the intervening chronology. A [1953 government
  list](https://www.archives.gov/files/research/jfk/releases/docid-32361960.pdf#page=3)
  gives the abbreviated name, not an OSS rank. The captain and major
  filings retain separate profiles; neither has been assigned his
  employment or service. The six qualified historical notes were
  amended under the original claim IDs. The reviewed 109-image 1931
  reference copy has SHA-256
  `068feb6511b942ac2b0180c735c6248f874909c3a7a6dddd1dc1d3a0646dbdc3`.
- **Jean Y. Quentel.** The French Service historique de la Défense
  [network-agent inventory](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf)
  lists dossier **GR 28 P 4 168 / 10** and cross-references **GR 16 P
  494919**, which the [Resistance personnel inventory](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_Q.pdf#page=14)
  names for **Jean Yves Jacques Marie Quentel**. Neither finding aid
  selects the Box 627 or Box 628 OSS filing or supplies a verified
  pre-OSS affiliation for either. Read the French dossiers and compare
  both OSS files.

## Checkpoint and verification

Added **21** research attempts, **5** affiliations and **8** new claims
(**1 high**, **5 qualified medium**, **2 conflicting**). Revised seven
existing claims, including the Luther Quick conflict; the net increase
was **23** claim-to-source links. Batch dispositions: **9** archival
review, **6** identity review, **3** temporal review and **3** conflicting.

Index coverage remains **23,978 / 23,978** linked rows. All **23,932**
active profiles have a logged research attempt, a documented source
inspection and an archival assessment. **805** have a verified employer
(**3.3637%**); **2,098** have a verified affiliation (**8.7665%**). There
are **12,054** profiles in archival-review status, **15,275** citations,
**8,944** distinct source documents and **15,912** claims in the public
export. See the [full status and confidence counts](research_coverage.md).
Source-inspection coverage is not completed historical research coverage.

SQLite integrity, foreign keys, printed-field and mapping preservation,
idempotent re-import and the [200-profile audit](profile_audit.md) passed.
The Python suite ran **1,258** tests with **one** private-fixture skip;
that fixture passed separately. Seven affected and adjacent public
profiles were checked directly. The staged export verified **67** assets
(**193,083,951 bytes**; SHA-256
`246efa9958a62e60502e464e08d00322222f71cf3ffe7a77c02e18888e0d6510`)
and **69** artifacts passed the public identifier audit. No site build or
deployment was performed for this batch; the live site remains the
[Batch 1360 release](release_batch_1360.md).

Resume from the closed private `batch1363-box627-recheck.sqlite` or
replay this bundle into a private copy of the Box 626 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box627-closeout_batch-1363_2026-12-05.json
```

Next: **Box 628**, **23** filings on p. **381** (row **19**, rows
**30–46**) and p. **382** (rows **1–5**), at the same location.
