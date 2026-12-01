# Batch 1171: page 261 closeout

All **46** original rows on [page 261](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=261)
now have individual manual source reviews. This release adds **28** cited
claims (**13 high, 15 medium**) since page 260. All 46 profiles already had a
discovery-only Library of Congress attempt; the number of profiles with any
recorded attempt therefore remains unchanged.

## What the sources establish

- **Kenneth Kurihara** lectured in economics at the **University of the
  Philippines** for three years, according to a [1943 Daily Iowan notice](https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-09-30.pdf#page=3).
  The same notice announced a separate Army teaching appointment at Yale,
  not proof of a Yale employment contract, reporting date, or the role
  immediately before OSS.
- **Andrew Yoshinobu Kuroda** taught Japanese for an Army school at the
  **University of Michigan** before joining OSS in May 1944, per
  [Herb Gordon’s 1952 interview](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.034_%2301_Jan_05_1952.pdf#page=2).
  This government assignment is not counted as university employment.
  His Wapato and Salem pastorates and seminaries remain separate earlier roles.
- **Mary Carson Kuschke** sailed with an **Orthodox Presbyterian Church**
  mission in August 1940. The [July announcement](https://opc.org/cfh/guardian/Volume_8/1940-07-25.pdf#page=15)
  describes her intended role as missionary helper in Harbin; the
  [September notice](https://opc.org/cfh/guardian/Volume_8/1940-09-25.pdf#page=16)
  confirms departure, not arrival, length of stay or salary. The mission
  affiliation attaches only to the initialized row. The other Mary Kuschke
  filing remains separate. Her [1944 WAC notice](https://opc.org/cfh/guardian/Volume_13/1944-04-10.pdf#page=14)
  corroborates the person but does not establish an earlier posting before OSS.
- **Walter P. Kuzmuk** served as an Army infantry officer before OSS and
  attended Ohio University. The [veterans biography](https://www.uavets.org/wp-content/uploads/UAV-Tribune-2021-June.pdf#page=15)
  supports the sequence, but the [independent regimental history](https://www.abmc.gov/news-events/news/why-would-anyone-jump-out-perfectly-good-airplane-part-3-517th-parachute/)
  leaves the exact unit unverified. No civilian employer is claimed.
- **James D. Kuntuzos** has an independently corroborated Army identity:
  the [cemetery register transcription](https://www.interment.net/data/bel/henri-chapelle-american-cemetery/records-k-l.htm)
  returned one matching name and exact numeric field, confirmed in memory.
  The dated entry does not establish the chronology of his Army and OSS
  appointments; no work or assignment claim is published.

There are **3** completed profiles, **1** documented earlier employer,
**13** occupation-only profiles, **5** source conflicts, **10** identity
reviews and **14** archival referrals. The reversed-name Braho/Kute index
pair and the Kuznecoff–Volosen field collision remain visible and unmerged.

## Recorded coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a documented attempt | 22,695 (94.8272%) |
| Profiles with a verified named employer | 716 (2.9917%) |
| Profiles with a verified affiliation | 1,712 (7.1533%) |
| Profiles assessed for archival follow-up | 21,492 (89.8007%) |
| Profiles without a recorded attempt | 1,238 |
| Profiles requiring archival review | 11,718 |
| Citations / distinct source documents | 11,567 / 6,949 |

Claims: **2,105** confirmed, **6,733** high, **4,385** medium, **535** low,
**513** conflicting and **5** unresolved. The full disposition counts are
in the [coverage report](research_coverage.md). An archival assessment does
not mean that the paper file was inspected.

## Resume

Use the SQLite-validated private backup
`research/backups/batch1171-page261-closed.sqlite` in the active workspace.
To replay from a copy of the [intermediate checkpoint](research_batch_1171_page261_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page261-closeout_batch-1171_2026-11-30.json
```

Continue on page 262. Record separate evidence for employment, education,
military attachment and predecessor roles; do not infer that every Allied
officer funded or supplied by OSS formally joined it.
