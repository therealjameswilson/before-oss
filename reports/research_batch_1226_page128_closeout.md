# Batch 1226: Page 128 closeout

The final **26** profiles on page 128 received first documented
source inspections. All **46** printed originals on the page have
linked inspections. No physical personnel folder was opened, and
no new employer was verified or published.

- **Robert Dupaix:** the [French BCRA file inventory](https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=66)
  records the full name **Robert Louis Maurice Dupaix** and alias
  **Robert Dugay**. The [Proust history](https://www.plan-sussex-1944.net/en/plan-proust.html)
  and [independent chronology](https://polejeanmoulin.com/resources/HISTORIQUE-2ieme-GM-INFILTRATIONS-EN-FRANCE-rev105-31072022.pdf#page=196)
  link the uncommon name and alias to the OSS-associated Image team
  but disagree on whether he was an observer or a radio operator.
  This supports a high-confidence identity, not a dated pre-OSS
  job or transfer. The follow-up identifies the U.S. Box 206 and
  NARA M1623 roll 4 leads and the French dossiers to request.
- **Loyal Durand Jr.:** the [University of Wisconsin regents minutes](https://asset.library.wisc.edu/1711.dl/JVIDJAKT5PDR68X/E/file-64542.pdf?dl=#page=18)
  record a paid geography appointment from July 29 to September 18,
  1943; the original page image confirms the dates and title. A
  [1934 planning map](https://www.chequamegonbay-history.com/files/EnduringCutover_LELarson.pdf#page=418)
  names him as a land planning consultant but does not prove who
  employed him. Both findings are held for review: the unnumbered
  OSS filing still lacks a separate identity marker, and the
  university appointment cannot be placed relative to OSS.
- **Open comparisons:** an Army veteran named Victor R. Dunning
  remains plausible, the Peter F. Durante cemetery entry gives a
  World War I private rather than a verified WWII OSS sergeant,
  and the French inventory supplies distinct André Durand dossiers.
  No employment or military chronology was assigned from these
  comparisons. Among **31** saved newspaper pointers, **13** timed
  out, returned an access error, or otherwise could not be opened
  during this batch. All **31** remain unreviewed at image level.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,095 |
| Profiles still lacking a first documented inspection | 838 |
| Uninspected profiles on page 128 | 0 |
| Uninspected profiles on page 129 | 46 |
| Profiles with verified named employers | 761 |
| Profiles with verified affiliations or status | 1,867 |
| Profiles assessed for archival follow-up | 23,144 |
| New citations / newly counted distinct source documents | 21 / 20 |

The [coverage report](research_coverage.md) gives all research-status
and claim-confidence counts, including the two medium-confidence held
claims. A source inspection does not close the research protocol.
The checkpoint passed SQLite integrity and foreign-key validation.
The first test run hit a SQLite disk I/O error while creating a
temporary test database. The affected test and the full **854**-test
suite passed on rerun in an isolated temporary directory. It was not
built or deployed.

Resume with the private Batch 1226 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 129 --limit 46
```

The pinned Army release has already been compared against page 129.
Thirteen of the fifteen eligible exact fields yielded one hit: eleven
name agreements and two name disagreements. The three separate
leading-zero comparison leads did not return hits. These are inputs
for the next review, not additional research outcomes.
