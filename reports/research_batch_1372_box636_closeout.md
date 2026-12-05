# Batch 1372: Box 636 documentary review

Reviewed **27** printed filings linked to **26** profiles at
**230/86/39/02**: printed page **386**, rows **7–8 and 10–34**.
The rendered columns confirm that row 9 is Box 635, not Box 636.
Clipped notes, including `WWII ce`, `extract fr`, `1st Lt A`,
`Certificat`, `Extract fr`, and `photogra`, remain unexpanded.
The printed `French` note is not by itself evidence of an individual's
nationality or prior branch.

## Findings

- **Everett S. Redmond.** Rows 13 and 14 are separate printed filings
  with rank forms `T-5` and `T/5`; the latter also has the clipped
  `WWII ce` note. Both link to the same existing person and the same
  exact-field [Army entry](https://catalog.archives.gov/id/1263923).
  The June 1943 intake and student category each appear once as evidence,
  with no named school, completed degree, or first OSS date.
- **Ralph H. Redford.** The [original journal contents](https://cdsg.org/wp-content/uploads/2026/02/TOC-Coast-Artillery-Journal-AAJ-1922-1954.pdf#page=174)
  date the issue with his captain byline to **1 October 1942**,
  after the creation of OSS. A publication byline does not establish
  his unit or the first date of his OSS appointment. The existing
  affiliation now records wartime rank with uncertain temporal
  relation instead of implying documented earlier duty.
- **Hugh Francis Redmond.** A [later biography](https://www.irishcentral.com/roots/history/hugh-francis-redmond-cia-hero)
  reports Civilian Conservation Corps enrollment before his Army
  service. It is a qualified public work-relief affiliation, not a
  named civilian employer. The [National Archives enrollee guidance](https://www.archives.gov/st-louis/civilian-personnel/ccc-holdings-access)
  describes ongoing digitization; no individual enrollment record
  was reviewed. The previously identified CIA log and
  [Downey's published recollection](https://cup.columbia.edu/book/lost-in-the-cold-war/9780231199124/)
  support wartime Army paratrooper service, not the exact first OSS
  date or consistent rank details. Postwar intelligence or importer
  work was not projected backward.
- **Other Army findings.** Ten compared rows match nine Army cards;
  eight cards have interpretable categories for this review. The
  examples include motor-vehicle repair, lithography, machine-shop
  work, office-machine operation, dairy processing, clerical work,
  sales, and the amended student category. They name no employer or
  school. The earlier code on William F. Reedy's February 1943 card
  is not expanded to student status. The postwar patent that names
  Martin Redovian does not establish prewar work.
- **Related chronology correction.** Margot Reck's existing identity
  claim in Box 635 retains the [obituary's OSS cartography evidence](https://www.legacy.com/us/obituaries/kansascity/name/margot-reck-obituary?id=4262627),
  while removing the statement that she subsequently joined the
  aviation program. The evidence does not establish that sequence.

## Checkpoint and verification

Added **26** reviewed person-level attempts, **19** affiliations, and
**19** claims, all qualified. Revised one affiliation and three claims
in place. Net changes: **41** claim-to-source links, **19** citations
to **8** additional distinct source documents, and no new organizations.
Box dispositions: **15** archival reviews and **11** temporal reviews.

All **23,978** printed source rows remain linked to **23,932** active
profiles. All profiles have a documented attempt, source inspection,
and archival assessment; there are **43,458** logged attempts.
**807** profiles have a verified employer (**3.3721%**), **2,108**
have a verified affiliation (**8.8083%**), and **11,978** are in
archival-review status. There are **15,470** private citations to
**9,038** distinct source documents. A logged attempt does not imply
completion. The [coverage report](research_coverage.md) specifies the
status and confidence counts.

SQLite integrity, foreign keys, immutable printed fields, person links
and repeat import passed. All seven [200-profile audit](profile_audit.md)
checks passed. Python discovery ran **1,301** tests, including a
database-backed fixture skipped in discovery and passed separately.
The staged export has **16,058** public claims and **67** verified
assets totaling **194,448,447 bytes**. Manifest SHA-256:
`658e2a16cf7de02c19d52cf5e417fa461f1e632fab9ff5f0c8e53b81c052a81d`.
Six direct profile checks passed. The audit found no unexpected full
identifiers in **69** staged artifacts. The live manifest still
matches [Batch 1371](release_batch_1371.md); Batch 1372 was not deployed.

Replay the [reviewed bundle](../research/evidence-box636-closeout_batch-1372_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box636-closeout_batch-1372_2026-12-05.json
```

Next: Box **637**, printed p. **386** rows **35–46** and p. **387**
rows **1–15**.
