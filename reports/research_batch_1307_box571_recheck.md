# Batch 1307 — Box 571

Reviewed December 3, 2026. Box 571 contains **30** printed rows: five
on [page 348](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=348),
24 on [page 349](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=349),
and one on [page 353](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=353).
All have location **230/86/37/07**. This review adds outcomes for
**29** profiles, including all **20** with one log behind a negative
disposition. Arthur R. Oldrey's already documented affiliation and
occupation were not duplicated or replaced.

## Findings and evidentiary boundaries

- **Ross C. Oldford** and **Darwin G. Oliver** match Army entry cards
  dated **August 26, 1941** and **October 15, 1940**, respectively.
  Both entries predate OSS; only Oliver's predates COI. The records
  do not establish their last pre-OSS units or direct transfers.
  Oldford's civilian category concerns mechanical treatment of metals
  (the amendment calls out stamping); Oliver's is a broadly defined
  chauffeur/driver category. Neither names a firm.
- **Paul N. Olafsen**, **Karl L. Olberg**, **David Oldashi** and
  **John G. Oldiges** have individually matched Army or reserve entry
  records in 1942. Olafsen's code describes retail managers, Olberg's
  describes students without naming a school, and Oldiges's describes
  railroad clerks without naming a railroad. Oldashi's category **993**
  has no confirmed definition in the checked tables. The first OSS date
  is still unknown for each.
  [Army record collection](https://catalog.archives.gov/id/1263923);
  code lists [image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171),
  [image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  and [amended image 304](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304).
- **James H. Oliver:** the probable candidate, scholar James Henry
  Oliver, taught classics at **Yale (1930–1932)** and undertook
  **Athenian Agora excavation and epigraphy (1932–1936)**. Both are
  qualified claims while the OSS identity is unconfirmed. The Agora
  project is an affiliation, not proof of salary. The previously
  qualified Barnard teaching record remains; no preceding duty or
  military transfer was established.
  [Rutgers classics directory](https://dbcs.rutgers.edu/all-scholars/8986-oliver-james-henry);
  [Yale inventory](https://ead-pdfs.library.yale.edu/2663.pdf#page=15);
  [American School publication history](https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1882-1942-appendix-iv).
- **Oaul Ouer** is printed exactly that way, and the box column on
  page 353 reads **571**, not the adjacent **579**. The review corrects
  the previous pull instruction, not the name. **Nicholas V. Olos**
  is also a noncontiguous Box 571 filing; the conflicting **Olds**
  Army card is not assigned as his history.
- The two **Roy A. Oleary / Olerud** rows remain separate
  filings with a shared-reference conflict. There was no padded Army
  match. A later technical appointment cannot establish a wartime
  posting. **George T. Olden** retains the printed T and is not merged
  with designer George Elliott Olden. The [CIA biography](https://www.cia.gov/stories/story/the-glorious-amateurs-of-oss/)
  documents the designer's OSS work, not the T filing.
- The **Prince Olaf** filing has a `recomm` note, not proof of a
  famous identity or an OSS appointment. Public Okie directory leads that
  could not be reopened were not used as final evidence. The two
  newspaper forms of **Setsuji Okumoto** are forename leads only;
  the press and camp location do not establish an employer.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Original printed rows linked | 23,978 / 23,978 |
| Active profiles with a source inspection and archival assessment | 23,933 / 23,933 |
| Logged original personnel-file reviews | 8 |
| Profiles with verified employment or self-employment | 794 (3.3176%) |
| Profiles with a verified affiliation | 2,009 (8.3943%) |
| Profiles in the requires-archival-review status | 12,545 |
| Negative-protocol dispositions | 425 |
| Negative dispositions with one nonplanned log | 59 |
| Known commissioned in that one-log subset | 0 |
| Citation records / unique source documents | 14,014 / 8,493 |

Research attempts are not completed historical profiles. Next in this
single-log sequence: **Box 572, page 349, row 24**. Full distributions
are in [research coverage](research_coverage.json).

Use a writable copy of the Batch 1306 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box571-recheck_batch-1307_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Repeat import leaves **29** new attempt logs, **13** affiliations
and claims (two high, eleven medium), **35** claim-source links,
**29** citation records for **12** newly represented documents, and
one new historical organization. Integrity checks passed for SQLite,
foreign keys, immutable source fields, memberships and 13 scoped
protected values. The Ouer routing is verified in the database. The
seven checks across the 200-profile sample and all **992** Python
tests passed. No original
personnel jacket was inspected and no website deploy was made.
