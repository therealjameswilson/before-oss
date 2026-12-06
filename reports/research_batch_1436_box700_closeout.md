# Batch 1436: Box 700 documentary review

Visually checked **23** filings at `230/86/40/04` on [p. 421 rows 43–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=421) and [p. 422 rows 1–19](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=422): Preston C Sharpe through Gustavus W Shaw. `Doris Sharrai`, `Doris A Sharrar`, both William H Shaul entries and Cautley N Shaw’s truncated `Squadro` remain separate and unchanged.

## Documentary decisions

- **Lee M. Sharrar.** The [November 1934](https://cdn.glo.texas.gov/ncu/SCANDOCS/archives_webfiles/arcmaps/webfiles/landgrants/PDFs/2/6/9/269135.pdf#page=51), [March 1940](https://cdn.glo.texas.gov/ncu/SCANDOCS/archives_webfiles/arcmaps/webfiles/landgrants/PDFs/2/6/9/269135.pdf#page=92) and [May 1943](https://cdn.glo.texas.gov/ncu/SCANDOCS/archives_webfiles/arcmaps/webfiles/landgrants/PDFs/5/3/0/530676.pdf#page=26) letterheads name him in the **Humble Oil & Refining Company** legal department. The [1937 reported decision](https://case-law.vlex.com/vid/texas-employers-ins-ass-892165564) names him as Humble's counsel. The previous **image 70** locator is a different February 1936 auditor's letter; the March 4, 1940 locator is **image 92**. Sustained use of letterhead does not prove continuous payroll, departure date, or his final civilian job. The cited oil-company employment stays visible as earlier work, not labeled last or immediate. The [1933 interview](https://newspapers.swco.ttu.edu/bitstreams/4d5f417b-abb3-4732-bba6-e6a781f223a5/download#page=3) still supports economics teaching at Rice Institute. [Rachel Newman's note 94](https://www.degruyterbrill.com/document/doi/10.1525/9780520412743-014/pdf#page=20) cites a June 16, 1931 letter from Sharrar as acting dean. This is a qualified additional role, pending inspection of the original letter and appointment records.
- **Doris A. Sharrar.** The [CIA biography](https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/) and [obituary](https://www.washingtonpost.com/local/obituaries/doris-bohrer-an-american-spy-in-world-war-ii-and-the-cold-war-dies-at-93/2016/08/18/000d43d0-63de-11e6-96c0-37533479f3f5_story.html) agree on Montgomery Blair High School graduation in 1940 and the later OSS typing job; the obituary confirms Doris Arlene Sharrar. The corroboration was added to Batch 014’s existing school record, not a second public affiliation. The civil-service examination is not employment. The gap between school and OSS still lacks a reliably named civilian employer, and the adjacent Sharrai filing remains distinct.
- **Cautley N. Shaw.** The [London Gazette](https://www.thegazette.co.uk/London/issue/33795/page/710/data.pdf#page=1) documents RAF Special Reserve status and the honorary rank in November 1931, not his entry date. [Frances Louise Wilkinson's thesis](https://wlv.openrepository.com/server/api/core/bitstreams/c373fe1b-e1a6-4cbd-ac05-55d004e32de7/content#page=134) discusses him among early No. 501 Squadron officer candidates, not with a personal dated posting order. The [PDSA account](https://www.pdsa.org.uk/what-we-do/animal-awards-programme/pdsa-commendation/spy-dog-crommie) and [Farm Hall history](https://www.jermynstreettheatre.co.uk/2023/03/the-history-of-farm-hall/) agree on his wartime leadership at that British site but emphasize different service connections. The workplace is not a payroll entity or a U.S. OSS appointment. The **Air Log** register is context only, not evidence of a job.
- **Shaul and other Army cards.** One William H Shaul field matches a different surname, while the other agrees on Shaul and H with a broken given-name field. Robert S Shaull is an independently supported spelling variant. The unaccepted William card contributes no posting or employer to either row. The Gustavus W Shaw Army entry dates to May 1945; its occupation code is not projected into pre-OSS history. Six verified occupation categories identify no named employer.

## Coverage

The **9** protected comparisons returned **5** exact name agreements, **3** literal conflicts (two previously reviewed spelling or field-format bridges and one withheld match) and **1** seven-digit padded miss. **10** filings produced bounded literal leads. The reviewed bundle adds **23** attempts, **16** new affiliations and claims (**7** high, **9** medium), **28** citation records and **14** distinct documents. It revises **3** affiliations and **7** claims. Ten evidence annotations and two manual-review flags changed; printed fields and memberships did not. Both imports left stable counts. SQLite integrity, foreign keys and automated checks of **200** stratified profiles passed.

The **23** dispositions include **10** identity reviews, **3** temporal reviews, **6** occupation-only, **3** primary archival reviews and **1** documented prewar employer. Overall there are **23,978** linked rows, **23,930** active profiles, **45,099** attempts, **16,915** citations, **9,744** distinct documents and **11,230** primary archival-review cases. Index linkage, documented attempts, source inspection and archival assessment remain **100%**, not completed historical research. **824** profiles have a verified named employer (**3.4434%**); **2,243** have verified affiliations (**9.3732%**). [Full confidence and status counts](research_coverage.md).

## Site verification

The reconciled Pages build has **26,294** HTML files: **26,293**
indexed routes plus 404. No prior indexed route was lost.
All **23,930** direct profiles agree with 26 public shards and 11
legacy redirects. All internal links resolve; **55,875** external
URLs were inventoried, not individually fetched. All **67** manifest
assets match (**205,523,053** bytes); the identifier audit found no
unexpected matches across **26,366** artifacts. Final staged manifest
SHA-256:

`aaae0dcf11653671410b5987fa0f6c3efa585241fa9bceb88a9ef365319322ba`.

All **1,560** Python tests and static type checks passed. The browser
suite detected a duplicate school entry in the initial projection.
After updating the existing affiliation in place and rebuilding from
Batch 1435, all **123** browser checks passed, including **30** axe
checks, across desktop, phone and tablet.

The [Batch 1431 deployment](release_batch_1431.md) remains live; its
manifest and the [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were independently rechecked. Batch 1436 is staged, not deployed.

## Resume

Replay on a private copy of the Batch 1435 checkpoint. The revised
bundle updates the existing Montgomery Blair school record in place.

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box700-closeout_batch-1436_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 701](../research/box701-opening_2026-12-06.md), **34** filings.
