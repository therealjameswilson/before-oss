# Batch 1458: Box 722 documentary review

Reviewed **27** filings at `230/86/41/01`: [printed
p. 433, row 26 and rows 33–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=433)
and [p. 434, rows 1–12](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=434).
The visuals confirm the earlier Box 721 Edith B Smith is a
separate filing and that Henry G, Henry N and Henry E Smith
are printed in that order. No source field or membership changed.

## Findings

- **Everett H Smith:** The nonshared Army field and name agree
  on row 38. The July 1942 record is a reserve entry, not active
  duty or OSS transfer. Its broad automobile-manufacturing
  category names no employer. The exact field on row 39 points
  to an incompatible name and supports no affiliation. The two
  filings remain separate; the unrelated name was removed from
  the rewritten conflict note.
- **Four other Army intakes:** The [Army bulk file](https://catalog.archives.gov/id/1263923)
  dates the January and March 1942 intakes of Eugene H Smith
  and Henry N Smith before formal OSS. It dates Glennard L
  Smith's intake to October 1942 and Harry B Smith's to October
  1943 without establishing their first posts or where they
  transferred from. The [VA memorial](https://www.vlm.cem.va.gov/GLENNARDLSMITH/11362C2)
  corroborates Glennard's wartime context and birth year; a
  football record from the 1980s belongs to a namesake.
  Aircraft construction, financial clerical work, sales and
  miscellaneous work codes identify no employers.
- **Foy E Smith:** The [1937–38 Moultrie directory](https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1937-38)
  names a candidate as manager of Atlantic Service Station,
  and the [1939–40 edition](https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1939-40)
  also associates the name with the station. The [1951–52
  directory](https://dlg.usg.edu/record/zgz_moultrie-cd_zgz-mcd-1951-52)
  distinguishes two people of the same name. No independent
  evidence links the prewar manager to the OSS jacket. The
  lead is recorded as withheld, not shown as oil employment.
- **Horatio B Smith:** [Columbia's wartime history](https://maisonfrancaise.columbia.edu/content/world-war-ii)
  describes a professor named Horatio Smith. The [published
  academic roster](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/67E4C6D4A5E5868105EA57128A8DED7A/S0030812900065184a.pdf/mla_volume_38_issue_4_cover_and_back_matter.pdf#page=184)
  names Horatio **Elwin** Smith. The initial does not match;
  Columbia names a different professor as its OSS participant.
  No academic employment is attributed to the indexed filing.

The protected cross-check covered **6** exact and **1**
padded field: **5** name agreements, **1** incompatible name
and **1** miss. **24** filings returned bounded literal-name
hits and **1** saturated. No literal name alone was accepted.

## Database audit and replay

Added **27** documented attempts, **5** affiliations and
**6** claims (**5** high and **1** withheld low), **17**
citations and **6** distinct source documents. Box 722 now
has **20** identity reviews, **5** occupation or affiliation
findings and **2** primary archival reviews. The 200-profile
audit, integrity and foreign keys passed. Replaying the
bundle on a fresh Batch 1457 copy reproduced the material
values of all nine audited tables. A repeat import did not
duplicate research records.

All **23,978** printed rows are linked. All **23,930**
active profiles have a logged attempt, source inspection
and archival assessment. Cumulative totals: **45,643**
attempts, **17,446** citations and **9,965** distinct source
documents. **827** people (**3.4559%**) have a verified
named employer; **2,261** (**9.4484%**) have a verified
affiliation. **10,907** remain in the primary archival-review
queue. These are coverage measures, not completed careers.

## Staged website and replay commands

The production build contains **26,325** routes plus 404,
with no route changes from Batch 1457.
All **23,930** profiles match the **26** public shards;
all **11** former profile URLs resolve. Internal links and
type checks passed. **56,030** external URLs were inventoried,
not all requested. **1,662** Python tests and **102**
browser checks passed, including **30** accessibility checks.
The privacy scan found **0** unexpected identifier matches
across **26,398** public artifacts. All **67** manifest assets
matched (**209,293,991** bytes). Staged manifest SHA-256:
`cea23565d8dacac8952440e809e1d772967ea8c2880ddecebe2f8c21de86549a`.

Replay on a private copy of Batch 1457:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box722-closeout_batch-1458_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

This is staged; [Batch 1452](release_batch_1452.md) is still
public. Next: [Box 723](../research/box723-opening_2026-12-06.md),
**31** filings.
