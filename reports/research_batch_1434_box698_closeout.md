# Batch 1434: Box 698 documentary review

Visually compared the **21** filings on [printed p. 420, rows 40–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=420) and [p. 421, rows 1–14](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=421): Dorothy Shackelton through Alice Shanahan at `230/86/40/04`. Preserve each distinct spelling and the printed grades, including `M/SGT`, `LT CMD`, and `T/4`.

## Documentary decisions

- **John M. Shaheen.** The [Ford Presidential Library biographical sheet, PDF image 8](https://www.fordlibrarymuseum.gov/sites/default/files/pdf_documents/library/document/0204/1513374.pdf#page=8) names his earlier **Banking Department, State of Illinois** department-head job, University of Illinois and University of Chicago attendance, and pre-Pearl Harbor Naval Reserve call-up. It places Navy Department service in the Office of the Secretary of the Navy before describing OSS service, but does not date the office assignment or establish the immediate predecessor. [The National Park Service](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm) independently documents his Illinois Republican Party publicity role before the cited wartime mission; it does not prove party payroll or the exact relationship to his bank-regulatory work. Neither is described as his last civilian job. Nothing in these records places his later refinery ownership before OSS; he is not added to Oil Companies.
- **Kurt Schaffenberger.** The indexed Shaffenberger spelling is preserved. [Two colleagues' interviews in Alter Ego 55](https://twomorrows.com/media/AlterEgo55Preview.pdf#page=11) support Pratt attendance and clarify the transition to the studio around May 1941. [His own interview](https://www.kenmeyerjr.com/uploads/5/5/7/8/55780583/gv2.pdf#page=4) identifies Binder Studio as his earlier civilian employer and distinguishes the Army art assignment before OSS. Pratt was a school, and the studio's work for Fawcett does not itself identify Fawcett as his employer.
- **Lawrence B. Shallcross.** The [official OSS award, 19 July 1945, PDF image 80](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=80) corroborates the name, grade and Cavalry identity. The [public compilation](https://www.scribd.com/document/55434364/Whoswho-US-Intel) quotes 1948 notes describing Ninth Army G3 and Third Army G2 assignments in 1944–45. Both are qualified; that source and the award do not prove the OSS transfer date. The [December 1940 Senate insurance list](https://www.congress.gov/76/crecb/1940/12/09/GPO-CRECB-1940-pt12-v86-34.pdf#page=6) contains Cecil F. Shallcross and Lawrence B. Elliman, not Lawrence B. Shallcross.
- **Muddassir A. Shamsee and Daniel Shacter.** [R. J. Moore, note 63](https://www.cambridge.org/core/journals/modern-asian-studies/article/abs/jinnah-and-the-pakistan-demand/38775F354C51EFD61F1F50A3A29D5C85) locates an undated collective commendation attached to September 1939 material. This is context for the candidate's name, not a dated job or an OSS match. The [Library of Congress roster](https://guides.loc.gov/european-mission/representatives) does not place the probable Shacter candidate in its mission until November 1945 and is not pre-OSS work.
- **Army cards.** Three exact, nonshared fields agree (Jack Shafer, Andrew W. Shaffer, Theodore F. Shaffer). Of the four misses, Eugene Shaffer was a seven-digit zero-padded lead, not an exact comparison. Seven filings have bounded literal leads; the five Army cards for Robert B. Shaffer do not identify the indexed naval officer. Andrew Shaffer's carpenter and Theodore Shaffer's motor-vehicle mechanic classifications identify occupations, not a contractor or garage. The 992 field on Jack Shafer's card remains unmapped.

## Coverage and replay

The bundle adds **21** reviewed research attempts, **13** new affiliations and claims (**9** high and **4** medium), **20** citation records, and **9** distinct documents. It revises **2** affiliations and **5** claims. Six index/link evidence annotations and one manual review flag changed; printed fields and source memberships did not. Both imports leave a stable result. SQLite integrity, foreign keys and automated checks of **200** stratified profiles passed.

The 21 dispositions are **11** identity reviews, **2** temporal reviews, **2** occupation-only, **4** primary archival reviews, **1** earlier-employer result and **1** already verified employer. Overall: **23,978** linked rows, **23,930** active profiles, **45,048** attempts, **16,871** citations, **9,722** distinct documents and **11,271** primary archival-review cases. Index linkage, attempts, source inspection and archival assessment remain **100%**, not completed research protocols. **823** profiles have a verified named employer (**3.4392%**); **2,238** have verified affiliations (**9.3523%**). [Status and confidence counts](research_coverage.md).

The Pages-compatible build has **26,292** HTML files, including
**26,291** indexed routes and 404. No prior route was lost. All
**23,930** direct profiles match the **26** shards, and **11** legacy
redirects work. All internal links resolve; **55,857** external links
were inventoried, not individually fetched. All **67** manifest assets
match (**205,163,172** bytes); the identifier audit found zero
unexpected matches across **26,364** artifacts. Manifest SHA-256:

`ec681af24dfbf1ab6bc8548929c7c22ac55f64af2d25bc3f5209fa83509f6cac`.

**1,553** Python tests and static type checks passed. After removing
reproducible old preview copies to restore disk space, **102** browser
checks passed on desktop, phone and tablet, including **30** axe
checks. The remaining **3** passed after correcting their selector to
use the actual profile section for Shaheen's earlier roles.
The [Batch 1431 release](release_batch_1431.md) remains live; its manifest
and the [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were rechecked. This batch is staged, not deployed.

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box698-closeout_batch-1434_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 699](../research/box699-opening_2026-12-06.md), **28** filings.
