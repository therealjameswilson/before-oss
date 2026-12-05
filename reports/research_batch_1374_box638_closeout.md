# Batch 1374: Box 638 documentary review

Reviewed **32** printed filings linked to **32** profiles at **230/86/39/03**:
printed p. **387**, rows **16–46**, and p. **388**, row **1**. The page
images preserve the clipped notes as printed, including `French c`,
`certificat`, `also pos`, `British A` and `extract fr`. None of those
abbreviations independently establishes a prior employer, citizenship
or military assignment. No date, occupation or branch was transferred
from the differently named candidates for Jack Reichenstein, Andrew G.
Reid Jr. or Richard K. Reilly.

## Findings

- **Bertram Reifkind** worked in the **Library of Congress, Division of
  Books for the Adult Blind**. The [fiscal 1944 report's appendix
  heading](https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf#page=143)
  and [staff entry, printed p. 146](https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf#page=147)
  explicitly place him among employees who left the Library to enter the
  armed services. The [1945 staff roll](https://tile.loc.gov/storage-services/service/gdc/scd0002/0000/00000738657/0000738657.pdf#page=206)
  names the same division. This verifies the last civilian employer before
  military service, not an immediate pre-OSS affiliation or a particular
  Library job title. The independently matched Army card gives April 1943
  intake and a broad stenography and typing classification.
- **Felix Reichman**, documented as **Felix Reichmann**, worked for the
  family bookselling firm in Vienna. [Hendrik Edelman's archival
  biography](https://geschichtegesichtet.univie.ac.at/data/Edelman.pdf)
  dates partnership to **1926**; the [Austrian provenance
  lexicon](https://www.lexikon-provenienzforschung.org/reichmann-alois-buch-und-antiquariatshandlung),
  citing the Vienna commercial register, dates his admission to **1927**.
  Both years are visible and neither is substituted for the other. His
  studies in Vienna and Chicago are not counted as employment. His earlier
  connection to Leo Olschki & Co. in Florence is published as a qualified
  training affiliation, not a documented paid job.
- **Alfred Reifman** studied at the University of Michigan, as documented
  in the [Foreign Service Journal](https://afsa.org/sites/default/files/fsj-2015-01-02-january-february.pdf#page=82);
  the [Senate record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=67)
  lists the degrees and dates his price-administration employment to
  June 1941–October 1942. The [National Archives administrative
  history](https://www.archives.gov/research/guide-fed-records/groups/188.html)
  dates the formal OPA title to August 1941; the retrospective name
  is retained without asserting a separate earlier appointment.
- **Arthur F. Reinhardt** worked on an **unnamed neighboring dairy farm**
  while still in school, as the [CIA biography](https://www.cia.gov/stories/story/spy-sites-footprints-in-the-forest/)
  documents. His family farm is not identified as the employer. His
  high-school graduation in 1943 and later Scott Field communications
  training are separate from the dairy work and corroborated by the
  [National Park Service](https://www.nps.gov/articles/instructing-for-dangerous-missions.htm).
  The farm is not asserted to be his last civilian employer.
- **Army comparisons:** seven exact-name protected-field matches and
  one agreeing given-name/surname match with an omitted middle initial.
  The latter, Richard W. Reilly, remains qualified and names no school.
  General farm work, metalwork, purchasing, acting and surveying are
  categories, not named jobs. Three Army intake dates precede formal OSS
  but not COI; none proves a direct transfer. John J. Reilly's late
  padded-field lead postdates OSS dissolution and is not a prior role.

## Checkpoint and verification

Added **32** reviewed attempts and **21** affiliations and claims; amended
**3** existing affiliations and their claims in place. Net changes:
**52** claim-to-source links, **24** citations to **8** additional
distinct documents, and **2** organizations. Box outcomes: **19**
archival-review cases, **6** temporal reviews, **3** conflicts, **3**
verified-employer profiles, and **1** previously completed profile.

**23,978 / 23,978** printed filings remain linked to **23,932** active
profiles. Every active profile has a documented research attempt, source
inspection and archival assessment; there are **43,517** logged attempts.
**808 / 23,932** profiles have at least one verified employer (**3.3762%**);
**2,115 / 23,932** have a verified affiliation (**8.8375%**). **11,964**
remain in archival-review status, with **15,521** citations to **9,057**
distinct documents across the database. See [coverage](research_coverage.md)
for the confidence and disposition breakdown. A documented attempt is not
an exhaustive historical result.

SQLite integrity, foreign keys, immutable source fields, person links
and repeat import checks passed. The [200-profile audit](profile_audit.md)
passed all seven checks. Python discovery ran **1,311** tests with one
database fixture skipped there and passed separately. Six staged profile
checks distinguished verified work, student status, qualified occupations
and the conflicting Richard K. Reilly match. The public snapshot
contains **16,102** claims and **67** verified assets totaling
**194,863,448 bytes**; the scan found no unexpected full identifiers in
**69** artifacts. Staged manifest SHA-256:
`44e16130e720022c846a08f6ef9c8411d5058ca9be19d9fcb09750ba37eb6c2d`.
The live manifest still matches [Batch 1371](release_batch_1371.md).
Batch 1374 was not deployed.

Replay the [reviewed bundle](../research/evidence-box638-closeout_batch-1374_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box638-closeout_batch-1374_2026-12-05.json
```

Next: Box **639**, **32** filings at the same location on printed p.
**388**, rows **2–21** and **23–34**. Row **22** must not be carried
into the Box 639 batch.
