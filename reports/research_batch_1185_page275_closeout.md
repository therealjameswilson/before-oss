# Batch 1185: page 275 closeout

All **46** original rows on [printed page 275](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=275)
remain linked to **45** profiles, each with a first research outcome.
The two original Ira N. Levy appearances were already linked to one
profile. Both independently return the same Army Reserve card; the
sources remain separate and the card and reviewed person are counted
once. The two Stuart M. Levine filings remain separate; only the
independently corroborated filing receives the student-status claim.
The [opening checkpoint](research_batch_1185_page275_opening.md) is
superseded.

- **Kurt Lewin:** [Neue Deutsche Biographie](https://www.deutsche-biographie.de/gnd118572431.html#ndbcontent),
  the [University of Iowa newspaper](https://dailyiowan.lib.uiowa.edu/DI/1947/di1947-02-13.pdf#page=4),
  and the [academic career chronology](https://www.transatlanticperspectives.org/entries/kurt-lewin/)
  support earlier psychology appointments in Berlin, at Cornell, and
  at Iowa. A [Columbia dissertation](https://files.core.ac.uk/download/pdf/161442013.pdf#page=160)
  cites a colleague’s archival account of his OSS work. No post is
  labeled immediately pre-OSS; Iowa work continued into wartime. No
  claim is assigned to the separate **Kurt Levy** filing.
- **Roger Levy:** [Xavier Affre’s study](https://cinumedpub.mmsh.fr/Provence-historique/Pdf/PH-2010-60-241_6.pdf#page=12)
  identifies Captain Roger Lévy, alias Incidence, as a former Ministry
  of Finance employee and a former parliamentary aide. [Mission Union
  context](https://mvr.asso.fr/monnier/) places him with OSS officer Peter
  Ortiz, without proving formal OSS employment. These are two qualified
  claims, not immediate affiliations. The [Free French lieutenant’s
  separate career](https://www.ordredelaliberation.fr/fr/compagnons/roger-levy)
  does not supply an earlier job for the captain.
- **Alfred Levin:** The [scholarly memorial](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/9CD364C96FBD682D73AE76059F8F98D4/S003767790008414Xa.pdf/alfred-p-levin-19081984.pdf)
  reports wartime OSS service and earlier education at Brown and Yale for
  Alfred P. Levin. The indexed T-4 filing has no middle printed. Both
  educational claims are provisional and neither university is counted
  as an employer.
- **Walter Levy:** *Fortune* and *Petroleum Press Service* remain
  classified as media organizations. Covering the oil industry is not
  work for an oil company. **George Levitine’s** education and military
  claims are not copied to the separately printed **George Levetine**.
- Ten exact-field source-row comparisons retrieved candidates: eight
  accepted row decisions covering seven people, one held for additional
  corroboration, and one rejected for incompatible middle-name information.
  The seven supported work categories or student statuses do not name
  employers or schools. Three additional exact and three cautious
  short-field comparisons were negative. The initial-only and compound
  given fields outside the literal census are not negative results.

Page outcomes: **31 identity referrals**, **4 archival-review
dispositions**, **7 occupation/status outcomes**, **1 conflict**, **1
documented prewar employer outcome**, and **1 verified employer
outcome**. The total of **20 cited claims** comprises **11 high** and
**9 medium**. No physical personnel file was inspected.

| Coverage measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,283 (97.2841%) |
| Profiles with a verified named employer | 729 (3.0460%) |
| Profiles with a verified affiliation | 1,764 (7.3706%) |
| Profiles assessed for archival follow-up | 22,062 (92.1823%) |
| Profiles not yet attempted | 650 |
| Profiles in progress | 1,026 |
| Profiles with archival-review disposition | 11,821 |
| Possible duplicate groups | 717 |
| Citations / distinct evidence documents | 11,936 / 7,232 |

Whole-database claims: **2,107 confirmed**, **6,824 high**, **4,505
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The SQLite integrity and foreign-key checks passed. The 200-profile
audit checked structural integrity and publication boundaries, not
independent verification of each biography.

All **768 Python tests** and **78 release browser checks** passed,
including **30 axe accessibility checks**. The project-path build
verified **23,933** direct profiles and all internal links across
**25,869** HTML pages. The external-link check inventoried **54,350**
distinct URLs; it did not fetch them all. All **67** release-manifest
assets matched, and an independent audit of **25,941** public
artifacts found zero unexpected full protected identifiers.

## Resume

Use the private backup `research/backups/batch1185-page275-final.sqlite`
or replay the reviewed evidence and dispositions in order on a copy of
the opening checkpoint. The Army decision CSV targets project-side
candidate IDs and requires the existing candidate comparison.

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page275-army_batch-1185_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1185_page275_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page275-closeout_batch-1185_2026-12-01.json
```

Page 276 has 45 pending first reviews and one pre-existing review. Other
pending groups include pages 150–152, 277–280, 282–287, and part of 444.
First review does not mean a verified identity, an exhaustive review,
or an examined archival file.
