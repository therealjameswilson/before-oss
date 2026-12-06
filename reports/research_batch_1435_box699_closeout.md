# Batch 1435: Box 699 documentary review

Visually verified the **28** [printed p. 421 rows 15–42](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=421) from John J Shanahan through Walter R Sharp, all at `230/86/40/04`. `I | D` Shapiro, `Julius L` and `Julius A` Shanker, both John B Sharp and both Samuel L Sharp lines remain separate. The `CPL` applies to the first John B Sharp and to the separate John E Sharp.

## Documentary decisions

- **Karl J. Shapiro.** The nonshared Army field, initialized name, birth year and March 1941 intake agree with the poet’s [Library of Congress chronology](https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms013139/ms013139.pdf#page=3), [firsthand interview](https://www.theparisreview.org/interviews/2820/the-art-of-poetry-no-36-karl-shapiro) and [obituary](https://www.theguardian.com/news/2000/may/18/guardianobituaries2). He recalled working at a large library before his draft; [Christopher Joon Pho Lee, PDF image 24](https://api.drum.lib.umd.edu/server/api/core/bitstreams/2fde1154-ad9f-4de4-9d45-e68cc324b740/content#page=24) names the **Enoch Pratt Free Library**. This is separate from his Library School attendance, Johns Hopkins study and Medical Corps clerical work. A [2019 study, note 19](https://api.drum.lib.umd.edu/server/api/core/bitstreams/3af9bdc3-5a9c-49b6-a5c3-6735794a531f/content#page=99) calls him a graduate, but he recalled missing the final exam. No credential, exact library job title, last civilian employer or OSS transfer date is asserted. Sears-Roebuck night work is a separate, qualified result from the obituary; neither the traveling sales passage nor another person's oil business supplies a named employer for that earlier role.
- **Jack T. Shannon.** The [U.S. Army Special Operations History Office biography](https://arsof-history.org/icons/shannon.html) dates active duty to 1940 and recruitment from the Army to early 1944. The immediate affiliation is now high-confidence at the **Army branch** level; exact unit and transfer date remain open. The seven-digit comparison missed, and a [VA tribute](https://news.va.gov/32100/army-veteran-jack-shannon/) describes a different man who enlisted in 1951.
- **John B Sharp.** The upper `CPL` filing agrees with a March 24, 1943 Reserve card. The lower ungraded line hits a different given name and surname; it has a distinct Reserve date and no accepted job or military assignment. Both records and their original spelling remain. The two Samuel L Sharp files also remain separate.
- **Other comparisons.** John J. Shanhan and Tom C. Sharp Jr. are documented variants without alteration of the index. Julius L. Shanker’s lawyers-and-judges group gives no practice or court; Julius A. does not inherit it. Army civilian codes for John A. Shannon, Irving J. Sharp and Sol Shapiro identify occupational groups but no employer. The exact-name Pennsylvania civil record for Louis J. Sharlip does not identify earlier work.

## Coverage and replay

**18** eligible protected comparisons yielded **8** literal name agreements, **2** conflicts and **8** misses. Four misses were zero-padded leads. **19** filings produced bounded Army literal leads. The bundle adds **28** attempts, **20** affiliations and claims (**12** high, **8** medium), **16** citations and **8** distinct source documents. It revises **2** affiliations and **4** claims. Ten evidence annotations and one link status changed without altering printed fields or memberships. Reimport is idempotent; SQLite integrity, foreign keys and automated checks on **200** stratified profiles passed.

The dispositions are **13** identity reviews, **4** temporal reviews, **4** occupation-only, **5** primary archival reviews, **1** earlier employer and **1** completed immediate-affiliation review. Overall: **23,978** linked rows, **23,930** active profiles, **45,076** attempts, **16,887** citations, **9,730** distinct documents, and **11,248** primary archival-review cases. Index linkage, attempts, source inspection and archival assessment are **100%**, not completed research protocols. **824** profiles have a verified named employer (**3.4434%**) and **2,241** have verified affiliations (**9.3648%**). [Full status and confidence counts](research_coverage.md).

## Site verification

The staged Pages build has **26,293** HTML files: **26,292**
indexed routes and 404. No previous route was lost. All **23,930**
profiles agree with 26 data shards and 11 legacy redirects. All
internal links resolve; **55,864** external URLs were inventoried but
not individually fetched. All **67** manifest assets matched
(**205,355,577** bytes); the independent protected-identifier check
found zero unexpected matches across **26,365** artifacts.

Manifest SHA-256:
`d89fd3a7d7f57c67bee96e07a7a64b1d48965f25bc68dee210acde2de38caeb2`.

All **1,557** Python tests and static type checks passed. **111**
browser checks passed in the main run (including **30** axe checks)
and **3** more after updating the Shapiro test to target the profile
section that actually contains the three distinct roles. The [Batch
1431 snapshot](release_batch_1431.md) is still deployed. Its live
manifest and the [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were rechecked. This batch is staged, not deployed.

## Resume

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box699-closeout_batch-1435_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 700](../research/box700-opening_2026-12-06.md), **23** filings.
