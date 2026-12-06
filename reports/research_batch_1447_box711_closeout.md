# Batch 1447: Box 711 documentary review

Reviewed all **20** Box 711 filings at `230/86/40/06`:
[p. 426](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=426)
row 34 (Leona L Siberman, with the literal note `?move t`);
[p. 427](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=427)
rows 37–46; and [p. 428](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=428)
rows 1–9. Visual checks verified the interleaved row, printed
grades and location. No printed data, normalization or row-to-person
membership changed; eleven resolution annotations changed.

## Documentary decisions

- **Oliver M Silsby:** The [May 1944 personnel-board minutes,
  printed p. 62, entry LXXXVIII](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=61)
  agree with the index on the protected field and initialized
  name. They document Army entry on **February 3, 1943**, explicitly
  name the **Enlisted Reserve Corps** as predecessor, and date
  the OSS assignment to **June 1943**. This replaces the less
  precise immediate affiliation drawn from the obituary. The
  [NPS history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  corroborates the wartime radio role. The Area C course was
  training within OSS, not the predecessor. The exact date of
  reserve entry and earlier civilian employer remain unknown.
  No Army bulk card was recovered from the exact comparison.
- **Steve Silianoff:** The Army card dates February 1943 intake
  but has no usable birth-year or occupational entry. [Ted
  Peterson's interview-based account](https://cdn2.sportngin.com/attachments/document/0088/7752/1966_Book_Complete.pdf#page=27)
  and the [Pennsylvania Sports Hall of Fame](https://paeastborosshof.com/inductees-1993/)
  place the candidate at the University of Richmond in 1941–42.
  Peterson also reports 1943 Army training at the University of
  Minnesota. These are qualified student and military roles,
  not employment. The account does not establish the OSS
  transfer date. The separate Steve Sidianoff filing in Box 709
  receives neither role.
- **Choon Silasuvan:** The [1971 federal handbook's
  bibliography](https://files.eric.ed.gov/fulltext/ED059143.pdf#page=339)
  attributes a 1939 University of Michigan manuscript to an
  author with the indexed name in reversed order. It supplies a
  manuscript lead, not verified enrollment, employment, or an
  OSS identity match. No affiliation was assigned.
- **Army cards:** Twelve exact nonshared comparisons gave
  **9** name agreements and **3** misses; no padded comparisons
  were eligible. Ten names had bounded literal hits, including
  multiple namesakes for Louis J Silva and Milton Silverman.
  Only exact name-and-field agreements supply Army events:
  **6** intake dates and **3** Enlisted Reserve Corps entries.
  The technical manual resolves **8** civilian groupings, not
  workplaces. It identifies Stelvio Silvani's grouping as
  [general farm labor](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172).
  His June 1941 intake predates COI and formal OSS. Silva's
  August 1941 event does not establish a COI relationship.
  Jack M Silver remains separate from Jack M Silberman.

## Coverage and reproducibility

Added **20** research attempts, **19** affiliations, **19**
claims (**9** high and **10** medium), **25** citations and
**6** distinct source documents. Revised one existing affiliation
and three existing claims; one high claim rose to confirmed.
Replay did not increase counts. SQLite integrity and foreign
keys and the automated **200**-profile audit passed.

Box 711 dispositions: **9** temporal reviews, **6** primary
archival reviews, **4** identity reviews and **1** occupation-only
result. Cumulative totals: **45,363** attempts, **17,180**
citations, **9,854** documents and **11,084** primary archival
reviews. All **23,978** printed rows are linked. Of **23,930**
active profiles, all have a logged attempt, first source inspection
and archival assessment; **824** (**3.4434%**) have a verified
named employer and **2,250** (**9.4024%**) have a verified
affiliation. An assessment is not completion of the historical
research protocol. See the [coverage tables](research_coverage.md).

## Public projection

The staged Pages-base build has **26,309** HTML files, with
**26,308** directory routes and 404. No routes were lost; the
University of Richmond organization page was added. All **23,930**
profiles match **26** public shards; **11** legacy redirects
and internal links resolve. The build inventories **55,958**
external links; those were not individually fetched. Static
type checking, all **1,607** Python tests and all **99**
selected browser checks passed, including **30** axe checks on
phone, tablet and desktop.

All **67** manifest assets match (**207,363,502** bytes);
the independent identifier scan found **0** unexpected matches
in **26,381** artifacts. Manifest SHA-256:
`c08d46e29d6f89e2237770b5082bd3b55e82e3e5468f32c3ac080b963ded3db0`.
The batch remains staged; the [verified Batch 1445 Pages
release](release_batch_1445.md) remains live.

Replay on a private copy of the audited Batch 1446 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box711-closeout_batch-1447_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 712](../research/box712-opening_2026-12-06.md), **28** filings.
