# Batch 1446: Box 710 documentary review

Visually checked **28** printed filings, Robert K Sieben through
Mike Silaghi: [p. 427, rows 9–36](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=427),
location `230/86/40/06`. No printed data, normalization or
row-to-person membership changed. Eight existing source record
resolution annotations changed.

## Documentary decisions

- **Morris Siegel:** [Natalie F. Joffe's memorial, pp. 395–396](https://www.siegel-memorial.org/morris/morris-siegel-obit.pdf#page=1)
  identifies City College undergraduate study, Columbia graduate
  study, restaurant management and taxi work. It names neither
  civilian business. The [1941 Journal contents](https://anthrosource.onlinelibrary.wiley.com/toc/15481433/43/1)
  and the [Kansas Historical Society's 1941 register](https://www.kansashistory.gov/p/recent-additions-august-1941/12911)
  independently document authored research, not paid university
  work. Keep the Office of the Coordinator of Inter-American
  Affairs as a qualified **wartime government assignment**:
  [David H. Price's archival study, pp. 13–14](https://www.columbia.edu/cu/societyoffellows/price.pdf#page=13)
  supplies the Political Analysis Division role and discusses
  OSS work separately. Neither Price nor Joffe proves which
  appointment came first or whether the work overlapped.
  [RG 229](https://www.archives.gov/research/foreign-policy/related-records/rg-229.html)
  supplies the period agency name. Use the [Vassar Benedict
  papers](https://digitallibrary.vassar.edu/sites/default/files/2024-08/Guide%20to%20the%20Ruth%20Fulton%20Benedict%20Papers%2C%201857-1958.pdf#page=15)
  and [Chicago Eggan papers](https://www.lib.uchicago.edu/ead/rlg/ICU.SPCL.FEGGAN.pdf#page=129)
  as letter requests, not proof of a position. The common-name
  index identity remains probable despite the strong biographical
  evidence for the anthropologist.
- **Roger Siffredi:** The [GR 16 P](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_S.pdf#page=362)
  and [AC 21 P](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/249.pdf#page=1721)
  inventories agree about a French candidate. The
  [FranceArchives dossier index](https://francearchives.gouv.fr/facomponent/7cb085d8414cfcd78c5337babd5fd4d6c55683ae)
  adds a longer possible name but does not establish an alias,
  a unit or a match to Box 710. Preserve the printed
  `LT` and `French`. No role was assigned from the inventories.
- **Casimir A Sienkiewicz and Section Signal:** The [FRASER
  career memorandum](https://fraser.stlouisfed.org/archival-collection/committee-history-federal-reserve-system-1342/interview-mr-casimir-sienkiewicz-458311)
  and [1960 Federal Reserve annual report](https://fraser.stlouisfed.org/title/annual-report-board-governors-federal-reserve-system-117/1960-2416/fulltext)
  document a candidate banker's career, not a link to this OSS
  filing. The separate `Signal / Section` row is not identified
  as a person or assigned to a unit. Retain it for folder review.
- **Army intake:** Thirteen exact comparisons gave **7** full-name
  agreements, **2** disagreements and **4** misses; the one
  padded comparison missed. Eleven filings yielded bounded literal
  matches. Neither Robert K Sieben's nor Joseph V Sika's damaged
  Army name supplies a published dated event or occupational
  record. The seven exact agreements do support specific intake
  dates and broad civilian categories, including Frank I Siegel's
  [student grouping](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
  with unnamed school, and Mike Silaghi's [automobile manufacturing
  grouping](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  with unnamed plant. None is used to infer a military specialty or
  named workplace. Howard F Siegle's February 1941 intake predates
  COI; Mike Silaghi's February 1942 intake predates formal OSS
  but does not establish whether he ever served with COI.

## Coverage and reproducibility

Added **28** attempts, **19** affiliations, **18** claims (**7**
high and **11** medium), **22** citation records and **9** distinct
documents. Revised one prior affiliation and seven claims. Replay
did not increase counts. SQLite integrity and foreign keys and
the automated 200-profile audit passed.

Box 710 dispositions: **10** identity reviews, **9** primary
archival reviews, **7** temporal reviews, **1** conflict and
**1** occupation-only result. Cumulative totals: **45,343**
attempts, **17,155** citations, **9,848** documents and
**11,098** primary archival reviews. Verified named employer
coverage is **824 / 23,930** (**3.4434%**); verified affiliation
coverage is **2,249 / 23,930** (**9.3982%**). All **23,978**
printed rows are linked. All active profiles have logged
attempts, first source inspection and archival assessment;
these measures do not establish a completed historical research
protocol for every case. See the [coverage tables](research_coverage.md).

## Public projection

The staged Pages-base build contains **26,308** HTML files, with
**26,307** directory routes and 404. No routes were lost. All
**23,930** profiles match **26** public shards; **11** legacy
redirects and internal links resolve. The external-link inventory
contains **55,954** URLs, not individually fetched. Static type
checks and all **1,602** Python tests passed. All **108** selected
browser checks passed, including **30** axe checks across phone,
tablet and desktop.

All **67** manifest assets match (**207,176,749** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,380** artifacts. Manifest SHA-256:
`79a1d885f8824f05751bca827c153f641415f39fe6975b3891188eefe7de72e6`.
This batch is staged, not deployed. The [verified Batch 1445
release](release_batch_1445.md) remains public.

Replay on a private copy of the corrected Batch 1445 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box710-closeout_batch-1446_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 711](../research/box711-opening_2026-12-06.md), **20** filings.
