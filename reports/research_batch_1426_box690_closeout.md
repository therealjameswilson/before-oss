# Batch 1426: Box 690 documentary review

Visually checked **27** filings on [printed p. 416, rows 4–30](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=416).
All are filed at `230/86/40/03` without printed notes. The original
`Schwarsschild`, `Schwars`, `Schwarts`, `1ST SG` and `C.R.E`
remain as printed. No printed fields or profile memberships changed.

## Documentary decisions

- **Helen M. Schuyler.** An exact printed auxiliary identifier and
  matching initialized name link this filing to the **March 17, 1943**
  Women's Army Auxiliary Corps intake. That is not a first posting,
  the promotion to the indexed rank, or an OSS appointment. The
  official code lists a combined bookkeeping/cashier occupation
  group excluding bank cashiers, with no named employer. Identity
  rises from unresolved to high confidence.
- **Joseph R. Schurman.** The matching November 1942 card is
  a reserve entry, not active reporting. His [Washington Post obituary](https://www.washingtonpost.com/archive/local/2004/05/12/obituaries/fa822d14-fc58-4d4e-ae19-195878b7f2bb/)
  adds earlier Phillips Exeter attendance to his pre-service
  Cornell study. Both are education, not employment. Harvard's
  institutional account corroborates his later wartime OSS work.
- **Sam H. Schurr.** The [obituary](https://www.washingtonpost.com/archive/local/2002/03/17/obituaries/691b536d-e313-4008-bf75-a4f9c13575ae/)
  dates his Rutgers economics degree to 1938 and his National
  Bureau of Economic Research appointment to 1939. The [original
  NBER front matter](https://www.nber.org/system/files/chapters/c6310/c6310.pdf#page=8)
  credits the coauthored mining study and contains a December 1943
  director's note. It does not date NBER payroll or the move to OSS.
  The researchers' acknowledgments to industry contacts and
  the publication's subject are not evidence of oil-company employment.
- **Leopold Schwarsschild.** [Deutsche Biographie](https://www.deutsche-biographie.de/gnd118612093.html?language=en)
  supports the likely candidate's 1920 Frankfurt economic editorship,
  successive Berlin *Das Tage-Buch* roles, and early 1942 German-language
  radio commentary. The Paris *Das Neue Tage-Buch* record remains
  distinct. The radio biography retrospectively uses OWI's name before
  its [June 13, 1942 creation](https://www.archives.gov/research/guide-fed-records/groups/208.html).
  The commentary is a qualified program affiliation, not a named
  employer or an OSS appointment. The personnel link stays probable.
- **Parallel and later filings.** Only the second Albert H. Schuster
  filing has a matching Army name. Its combined filling-station and
  parking-lot category does not show that he worked for an oil company.
  The distinct first filing remains in conflict. Jerome C. Schuyler's
  November 1945 card uses the spelling Chuyler and helps identify the
  person, but is after OSS dissolution and is not used as pre-OSS
  work evidence. Sanford Schwars and Sanford Schwarz remain separate
  pending jacket comparison. No Carl Schuster museum or Navy role was
  released as a fact about the unbridged P-2 filing.

Ten full digit-field comparisons returned **8** cards and **2**
misses. Two cards received raw name-conflict flags: the first
Albert Schuster is a material conflict; Jerome Schuyler is a
one-letter variant, separately reviewed with his grade and field.
One short-field comparison missed. The printed auxiliary field gave
one additional match. Eleven literal-name probes returned **61**
cards without saturation. No complete identifiers are published.

## Coverage and validation

Added **27** attempts, **18** new affiliations and **18** claims
(**9** high and **9** medium); revised one NBER affiliation and two
claims in place. The bundle carries **44** claim-source links and
**25** citation records. Box dispositions: **9** identity review,
**6** temporal review, **8** primary archival review, **1** occupation
only, **1** conflicting, **1** earlier employer and **1** verified
employer. Replay was idempotent. SQLite integrity and foreign keys
passed; no claims or memberships were removed.

**23,978** source rows remain linked to **23,930** active profiles.
All have a documented attempt, source inspection and archival
assessment. The database has **44,834** attempts, **16,680**
citations and **9,643** distinct source documents. **821** people
have verified named employers (**3.4308%**) and **2,220** have
verified affiliations (**9.2771%**). **11,405** profiles have primary
archival-review status. See [all status and confidence counts](research_coverage.md).

The staged publication has **26,273** HTML routes, **23,930** direct
profiles in **26** shards, and **11** legacy redirects. No routes
were lost. All internal links resolve; **55,794** external URLs
were inventoried, not all fetched. The **67** manifest assets
matched (**203,555,261** bytes), and no unexpected protected
identifiers appeared across **26,345** artifacts. Manifest SHA-256:
`58eaac34e5afa6e7668d76d4c9e77ec09dc38fb342c9853248d319370cf0c5b7`.

The Python suite ran **1,524** tests with one checkpoint-dependent
skip; the corresponding file passed separately using the populated
database. The automated 200-profile audit and type checks passed.
The staged browser suite passed **15** Box 690, **33** core,
**6** analysis and **30** axe checks. The site kept the prior
live [Batch 1424 release](release_batch_1424.md); the new data is staged.

To replay on a private copy of the Batch 1425 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box690-closeout_batch-1426_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 691](../research/box691-opening_2026-12-06.md), **27** filings.
