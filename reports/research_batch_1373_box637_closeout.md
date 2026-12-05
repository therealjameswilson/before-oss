# Batch 1373: Box 637 documentary review

Reviewed **27** printed filings linked to **27** profiles at
**230/86/39/02**: printed page **386**, rows **35–46**, and page
**387**, rows **1–15**. Visual comparison confirms that John Regan's
`P-5` and Raymond Regan's `T-5` are printed in the middle-initial
column. Their already reviewed normalized grades and the original
cells remain separate. `British A`, `Italian Ar`, `French`,
`photogra` and the extract notations were not expanded into jobs,
citizenship, or military assignments.

## Findings

- **William Lane Rehm.** The [May 1916 University of Chicago Magazine](https://campub.lib.uchicago.edu/text/?docId=mvol-0002-0008-0007)
  publishes a firsthand statement that he entered the wholesale
  hardware business with **Hibbard, Spencer, Bartlett & Co.** after
  college and was still there. The [1919 alumni directory, image 310](https://upload.wikimedia.org/wikipedia/commons/7/7b/Alumni_directory%2C_the_University_of_Chicago%2C_1919_%28IA_alumnidirectoryu00chic%29.pdf#page=310)
  independently records his named 1914 degree; the degree is not
  employment. Neither source gives a precise job title, workplace,
  hire date or eventual departure.
- **Rehm's later finance work.** A [scholarly account by Nancy J. Jacobs](https://scielo.org.za/pdf/kronos/v41n1/12.pdf#page=16)
  identifies Brown Brothers Harriman and reports a later period of
  retirement before wartime service. These are qualified findings.
  The [NPS account](https://www.nps.gov/parkhistory/online_books/oss/chap1.pdf#page=21)
  independently supports an investment-trust background but does not
  name the trust. The two institutions are not equated, and neither
  finance role nor retirement is marked immediate. The [firm's
  archival finding aid](https://findingaids.library.nyu.edu/nyhs/ms78_brown_brothers_harriman/all/)
  points to former-employee records, MS 78, offsite Box 63, Folder 5;
  the folder was not inspected and its contents are not presumed.
- **Hans José Rehfisch.** [Kulturvolk's chronology](https://www.kulturvolk.de/erwin-piscator)
  and the [Neue Deutsche Biographie](https://www.deutsche-biographie.de/sfz104804.html)
  document joint direction of Berlin's Central-Theater in 1922.
  The latter records in-house counsel work for an unnamed film
  company from 1923 and a subsequent house-playwright relationship
  with the Berliner Staatsschauspiel. Neither theatre affiliation
  establishes the terms of employment. A [1942 cultural programme](https://archive.metromod.net/viewer.p/69/1470/object/5141-11258777)
  and [1944 anthology catalogue entry](https://heartfield.adk.de/node/1922)
  document exile work without proving when it fell relative to his
  first OSS appointment. The amended BBC record retains the qualified
  work connection and removes the unsupported 1936–1944 employment
  range. The historical organization name is now **British Broadcasting
  Corporation**, not its [pre-1927 predecessor](https://downloads.bbc.co.uk/historyofthebbc/1920s.pdf#page=1).
- **Army comparisons.** Seven exact-name protected-field matches
  give dated records and broad categories, including agriculture,
  secondary education, mechanics, masonry, warehousing, student
  status and semiprofessional work. Lewis Rees's December 1942
  card records **Enlisted Reserve Corps enrollment**, not activation.
  Merlin Reese's March 1941 entry predates COI and OSS; Andrew
  Regusis's April 1942 intake predates OSS, not COI. Neither date
  establishes a direct transfer. No date, branch or occupation
  from the differently named Army record is assigned to Raymond
  Regan.

## Checkpoint and verification

Added **27** reviewed attempts, **23** affiliations and **23** claims;
revised one affiliation and its claim in place. Net changes: **51**
claim-to-source links, **27** citations to **11** additional distinct
documents and **5** new organizations. Box dispositions: **17**
archival reviews, **8** temporal reviews, **1** identity conflict and
**1** documented earlier employer.

All **23,978** printed rows remain linked to **23,932** active profiles.
All profiles have documented attempts, source inspections and archival
assessments, totaling **43,485** logged attempts. **807** profiles have
a verified employer (**3.3721%**): Rehm's verified hardware job replaces
the count previously contributed by Rehfisch's stronger BBC
classification. **2,111** have a verified affiliation (**8.8208%**);
**11,971** remain in archival-review status. The database holds
**15,497** citations to **9,049** distinct documents. Full disposition
and confidence counts are in [research coverage](research_coverage.md).
A recorded attempt does not mean research is complete.

SQLite integrity, foreign keys, immutable printed fields, person links
and repeat import passed. The [200-profile audit](profile_audit.md)
passed all seven checks. Python discovery ran **1,305** tests, with
the database-backed fixture skipped there and passed separately.
Six direct staged profile checks passed. The public projection contains
**16,081** claims and **67** verified assets totaling **194,666,906 bytes**.
Manifest SHA-256:
`ab658b5a81dd8984413cc2d6e3963148596fe1deb876d20ba71b767b8801e0a9`.
No unexpected full identifiers appeared in **69** staged artifacts.
The live manifest still matches [Batch 1371](release_batch_1371.md);
Batch 1373 was not deployed.

Replay the [reviewed bundle](../research/evidence-box637-closeout_batch-1373_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box637-closeout_batch-1373_2026-12-05.json
```

Next: Box **638**, **32** filings: printed p. **387** rows **16–46**
and p. **388** row **1**.
