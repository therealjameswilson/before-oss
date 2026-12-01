# Batch 1219: page 126 Army and archival review

Recorded **14** first source inspections and **7** findings: two
high-confidence Army-entry occupation observations, four qualified
Army-entry observations, and one qualified earlier newspaper role.
No physical personnel file or new oil-company employer was verified.

- [Jonathan Haeber's Holyoke study](https://www.terrastories.com/holyoke/french-canadians.html)
  dates a Jacques Ducharme editorial in *La Justice* to 1940 and
  documents his ownership of the paper. [Madeleine Giguère's
  account](https://files.eric.ed.gov/fulltext/ED192567.pdf#page=90)
  independently identifies the writer as its former editor. The
  unnumbered OSS filing matches the name but not an independently
  dated locality, title or service record. The connection remains
  probable and does not establish the Springfield job, the last
  civilian employer, or the immediate pre-OSS affiliation.
- The [French defense archive register](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_D.pdf#page=678)
  gives a distinct reference for Pierre Duffourc, consistent with a
  French lieutenant in the OSS index. It does not establish his
  pre-OSS job, branch or first OSS date. No affiliation is assigned
  from his documented wartime resistance service.
- No occupation was transferred to William H. Dudley, William Duff,
  Walter N. Dugan, or Charles N. Duke from the exact-field lead
  alone. The two William Duff filings and the Duane M. Duff and
  Duane M. Duffy filings stay separate. The earlier Stevens Dukson
  shared-field conflict was retained and not counted again.
- George S. Duggar's [Bancroft correspondence finding aid](https://cdn.calisphere.org/data/13030/tj/tf487003tj/files/tf487003tj.pdf#page=53)
  spans wartime and later years. The [1949 trade journal](https://www.usmodernist.org/AECA/AECA-1949-01-12.pdf#page=92)
  establishes a postwar role, not an earlier city-planning employer.

| Working data | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,933 / 23,933 (100%) |
| Active profiles with a recorded source inspection | 22,981 / 23,933 (96.02%) |
| Profiles with a verified named employer | 758 / 23,933 (3.1672%) |
| Profiles with a verified affiliation or status | 1,858 / 23,933 (7.7633%) |
| Profiles assessed for archival follow-up | 23,041 / 23,933 (96.2729%) |

**952** profiles still lack a recorded inspection, including **29**
on page 126. The [coverage report](research_coverage.md) gives the
full disposition and claim distributions. The database has **717**
possible duplicate groups, **739** conflict flags, **12,516**
citations, **7,656** unique documents and **37,038** claim-source
links.

All **854** Python tests passed. SQLite integrity and foreign-key
checks passed and the private checkpoint contains all **14** new
attempts. The public [Batch 1215 site](release_batch_1215.md) remains
live. Batches 1216–1219 are **87** source inspections and **25**
findings ahead of that release. No site build was run for this
checkpoint.

Resume from the private `research/backups/batch1219-page126-opening.sqlite`
checkpoint, or replay the evidence and decisions on checkpoint 1218:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page126-opening_batch-1219_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1219_page126_opening.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 126 --limit 50
```
