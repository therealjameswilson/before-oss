# Batch 1244: Page 137 closeout

This checkpoint adds **31** first source inspections and one follow-up,
plus **five** medium-confidence findings and **11** citation records
(**seven** newly counted unique documents). All **46** printed
entries and **46** active profiles on PDF page 137 have a documented
source inspection. This is not a finding that their research is complete.

- **David P. Erlick:** A [Maryland Historical Magazine contributor note](https://msa.maryland.gov/megafile/msa/speccol/sc5800/sc5881/000001/000000/000318/pdf/msa_sc_5881_1_318.pdf#page=14)
  confirms his Harvard College education and wartime OSS service in
  China, but does not date the education. A separate same-name
  October 1942 Army card records a post office clerk category.
  That is not a named employer or an exact-field match.
- **Eduardo Ernouf:** The [Hoover OSS interview index](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=6)
  places a Marine Reserve second lieutenant of this distinctive name
  at Algiers. The numeral 25 is the interview page locator, not an age.
  A same-name November 1940 Army card separately records entry as a
  private and a general-office clerk category. No verified transfer
  date, exact field crosswalk, or named civilian employer was found.
- **Elmer B. Esch:** A caption from the [Army history office](https://arsof-history.org/oss/index.html)
  confirms the later OSS sergeant. One literal Army record with the
  same name and initial dates from September 1942 and records the
  general-industry clerk category. It does not identify an employer
  or a first OSS assignment date.
- **Identity and access:** The original PDF image reads **Hans S.
  Erichsen**, despite an inconsistent web rendition. Both Ericsson
  originals remain separate in their possible-duplicate group.
  Robert F. Erickson’s Algiers interview index is a new follow-up,
  not sufficient to attribute his Army candidate’s occupation.
  Two newspaper pages remained inaccessible and did not count as
  inspected. No original indexed personnel file was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented source inspection | 23,495 / 23,933 |
| Profiles still lacking a first inspection | 438 |
| Inspection gaps on pages 137 / 138 | 0 / 46 |
| Profiles with a verified named employer | 770 |
| Profiles with verified affiliations or status | 1,918 |
| Profiles assessed for archival follow-up | 23,514 |
| Citation records / unique source documents | 12,925 / 7,989 |

All **858** Python tests passed. SQLite integrity, foreign keys,
citations, chronological separation and protected-field checks
also passed. Status and confidence totals are in the [coverage
report](research_coverage.md). This checkpoint was not built or
deployed to the website.

Resume from the private Batch 1244 database:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 138 --limit 46
```
