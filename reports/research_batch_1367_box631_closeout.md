# Batch 1367: Box 631 documentary review

Reviewed **23** filings at **230/86/39/02**, printed p. **383**,
rows **2–24**. Rendered index columns confirm the literal notes
`Polish Ar`, `Also Ann`, `French`, and `Also Par`, and the index
name William F. W. Ram. The adjoining rows belong to Boxes 630
and 632, respectively. All printed fields and record links were kept.

## Findings

- **Joseph L. Raichle.** The [Foreign Service Journal service list,
  December 1944, pp. 682–684](https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf#page=42)
  names Lt. Cmdr. Joseph L. Raichle; the [OSS Director's roll list,
  Roll 85, A-8, files 234–246](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=122)
  names his OSS correspondence. The [April 1935 merger notice](https://fraser.stlouisfed.org/files/docs/publications/monthlybanknews/monthlybanknews_19350415.pdf#page=2)
  names him joint manager of the new firm's Denver office. A
  [1957 trade-journal account](https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19571107.pdf#page=5)
  reports that he stayed at **Harris, Upham & Co.** until entering
  Navy service in 1941, and documents earlier work at Otis & Company
  and Boettcher-Newton & Company. The 1935 source establishes a
  specific title at the merger, not throughout his later tenure.
  Harris, Upham is his last documented civilian employer before
  Navy service; neither it nor the Navy is assigned as his immediate
  OSS predecessor. The wartime service list does not establish a
  prior State Department assignment. Milton E. Raichle's Army
  record is distinct.
- **Joe Rajacic.** A [25 April 1945 wartime commendation in
  Sterling Hayden's personnel file](https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=62)
  matches the indexed name, Navy rating and protected identifier.
  A [later obituary](https://www.colonialchapel.com/obituaries/joe-rajacic)
  corroborates Navy and OSS service. Together these confirm the
  wartime identity, not the date or sequence of entry. No pre-OSS
  employer or immediate affiliation is assigned. Michael Rajacich
  and Robert Rajacich remain separate; Michael's proposed earlier
  career needs examination of the cited page in Dušan Babac's
  [2017 book](https://www.mod.gov.rs/eng/11747/ministar-vulin-na-promociji-knjige-srbi-americki-ratni-heroji-11747).
- **Six Army entries.** The [Army enlistment file](https://catalog.archives.gov/id/1263923)
  matches Maurice T. Ragsdale (17 July 1942), Charles E. Rahn
  (7 July 1942), Milton E. Raichle (23 February 1943), Archie B.
  Rainey (25 July 1942), Matti Raivio (10 May 1943), and Floyd B.
  Rambin (9 January 1942). The civilian codes document broad
  writing, clerical, sales, acting, driving and farm-work categories,
  respectively. They identify no employer. Rainey's entry is
  reserve enrollment, not evidence of activation or an acting
  engagement. Rambin's enlistment precedes formal OSS establishment,
  but not the creation of COI; it establishes neither his unit nor a
  direct transfer. A substantively different surname on Vincent P.
  Ralph's candidate card prevented assignment of the Army entry.

## Checkpoint and verification

Added **23** research attempts, **16** affiliations, **18** claims
(**1 confirmed identity**, **5 high**, **12 qualified medium**),
**44** claim-to-source links, **18** citations and **2** organizations.
Dispositions: **15** archival review, **6** temporal review, **1** identity
review and **1** verified employer.

All **23,978** printed index rows remain linked. All **23,932** active
profiles have a documented attempt, source inspection and archival
assessment. **806** have a verified employer (**3.3679%**) and
**2,100** have a verified affiliation (**8.7749%**); **12,025** remain
in archival-review status. There are **15,354** citations and **8,985**
distinct source documents. See the [coverage report](research_coverage.md)
for counts by confidence and status. An inspection or assessment does
not mean the historical research is complete.

SQLite integrity, foreign keys, immutable printed-field and row-link
checks, identifier exclusion from the replay bundle, and idempotent
re-import passed. All seven [200-profile audit](profile_audit.md) checks
passed. The Python suite ran **1,276** tests; the one private fixture
skipped by discovery passed separately. Direct projection checks
preserved the distinction between Raichle's civilian employer and
Navy service, and between the two similar Rajacic/Rajacich names.
The staged export contains **15,973** public claims, and all **67**
assets passed manifest verification (**193,674,053 bytes**; SHA-256
`f91d06d50b8945c0cec6d0912e64cecd262948e71cd715e2f01f2317654fd31e`).
No unexpected full identifiers were found in **69** public artifacts.
The site was not built or deployed for this batch; its public dataset
remains the [Batch 1360 release](release_batch_1360.md).

Resume from the private `batch1367-box631-recheck.sqlite` checkpoint
or replay the bundle into a private copy of Box 630:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box631-closeout_batch-1367_2026-12-05.json
```

Next: **Box 632**, **31** printed filings at **230/86/39/02**:
p. **383**, rows **25–46**, and p. **384**, rows **1–9**.
