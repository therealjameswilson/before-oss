# Batch 1364: Box 628 documentary review

Reviewed **23** filings at **230/86/39/01**: printed p. **381**, row **19**
and rows **30–46**, and printed p. **382**, rows **1–5**. Rendered source
columns confirm `French`, `Extract fr` and `One of t` without expanding
the clipped text. Quentel's p. 381 row 20 remains a separate Box 627 filing.

## Findings

- **Martin S. Quigley.** The [NYU oral history finding aid](https://findingaids.library.nyu.edu/tamwag/aia_030/all/)
  dates his Georgetown graduation to 1939; the [publisher's own history](https://www.worldradiohistory.com/Archive-International-Television-Almanac/2005/International-Television-Almanac-2005.pdf#page=43)
  reports he began at Quigley Publishing Company in 1939 and distinguishes
  him from Martin J. Quigley. Education is not employment. The career
  directory supports the earlier film-trade employment and a government
  assignment to COI in 1942. The precise COI departure is unknown;
  [Georgetown's wartime letters inventory](https://findingaids.library.georgetown.edu/repositories/15/archival_objects/1165750)
  gives film-industry and government context but not a direct transition.
  COI remains the *probable* immediate affiliation, distinct from the
  earlier publisher. The [federal handbook's bare-name War Production
  Board entry](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/pdf/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.pdf#page=45)
  is not assigned: [Martin P. Quigley's Missouri papers](https://files.shsmo.org/manuscripts/saint-louis/S0589.pdf#page=1)
  document a different writer with board employment, without proving which
  man held the specific title in the handbook.
- **Timothy B. Quill, Maurice A. Quirk and Frank D. Quisenberry.** The
  [Army file](https://catalog.archives.gov/id/1263923) supplies three
  exact, nonshared matches. Quill's **2 July 1942** enlistment card gives
  the correspondence-clerks category. Quirk's **21 October 1942**
  **Enlisted Reserve Corps** entry records the classification *students*,
  not a school or activation date. Quisenberry's **6 October 1942**
  intake gives the photoengravers category. The codebook was read
  visually at images 171, 304 and 173 respectively; no earlier named
  employer or immediate transfer is asserted. The shortened-field
  comparison for John E. Quintrell returned no hit.
- **Akeley P. Quirk.** A [declassified CIA historical working draft](https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WARCRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0003.pdf#page=6)
  independently identifies the naval lieutenant commander and points to
  wartime OSS records. [California bar admission](https://apps.calbar.ca.gov/attorney/Licensee/Detail/14768)
  is earlier professional status. The [Los Angeles council index](https://ens.lacity.org/clk/rmdroot/clkrmdroot326080310_12102012.pdf#page=22)
  gives a July 1945 attorney reference and does not establish a pre-OSS
  employer.
- **Robert S. Quinn and Jean Y. Quentel.** The [official Air Force
  history](https://media.defense.gov/2010/Sep/21/2001330256/-1/-1/0/AFD-100921-044.pdf#page=125)
  gives a likely candidate's 50th Fighter Group command start as
  **9 November 1943** and lists a successor on **1 December**. The latter
  is not independently recorded as Quinn's own end date, and the
  relationship to OSS remains unknown. The [French dossier inventory](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf)
  supports a qualified shared Quentel identity lead without selecting
  either OSS box or assigning him an earlier role.

## Checkpoint and verification

Added **23** research attempts, **7** affiliations and **11** claims:
**2 high**, **7 qualified medium**, **2 withheld low**. Three
affiliations and their claim statements were revised under stable keys.
The batch added **31** net claim-to-source links. Batch dispositions:
**16** archival review, **4** temporal review, **1** identity review,
**1** occupation-only finding retained, **1** documented earlier employer
retained.

Index coverage remains **23,978 / 23,978** linked rows. All **23,932**
active profiles have a research attempt, source inspection and archival
assessment; **805** have a verified employer and **2,098** have a verified
affiliation. **12,049** remain in archival-review status. There are
**15,298** citations and **8,957** distinct documents. See the [coverage
report](research_coverage.md) for the complete status and confidence
counts. Inspection is not completed research.

SQLite integrity, foreign keys, preservation of printed fields and row-to-person
mappings, and idempotent re-import passed. The [200-profile audit](profile_audit.md)
passed all seven checks. The Python test suite ran **1,262** tests with one
private-fixture skip; the private fixture also passed when run separately.
Ten affected and adjacent profiles were checked directly. The export
contains **15,921** public claims and verified **67** assets
(**193,184,845 bytes**; manifest SHA-256
`c5e8bbb3591b1729610471f2e6938889c27584851f4277c1f3ed273bc1af0a48`).
The identifier audit of **69** public artifacts found no unexpected full
identifiers. No site build or deployment was performed; the published
site remains the [Batch 1360 release](release_batch_1360.md).

Resume from the closed private `batch1364-box628-recheck.sqlite` or replay
the reviewed bundle into a private copy of the Box 627 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box628-closeout_batch-1364_2026-12-05.json
```

Next: **Box 629**, **18** filings, p. **382** rows **6–23**.
