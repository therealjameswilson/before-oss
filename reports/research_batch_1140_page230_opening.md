# Batch 1140 — page 230 opening checkpoint

The names and grades of all **46** printed entries were visually
checked. **3/46** have saved first reviews; the other **43** still
await individual outcomes. The pinned Army comparison produced
**13/17** exact-field leads, one with a shared field, and no
hits from **5** optional padded fields. Only the two reviewed,
nonshared exact matches below have been accepted at this checkpoint.

- **Wesley C. Jenkins:** The September 16, 1940 Army entry
  records the civilian code for truck farmer (market-gardening,
  not truck driving). It does not identify the farm, employer
  or whether he owned it.
- **Peter S. Jennison:** The September 3, 1942 Army entry
  records student status without giving a school. Its exact
  temporal relation to his applicable OSS filing is unknown.
  Later publishing records do not establish earlier employment.
- **Stig Jensen:** The [national biography](https://biografiskleksikon.lex.dk/Stig_Jensen)
  and [Danish National Museum caption](https://samlinger.natmus.dk/fhm/asset/241000)
  corroborate a same-name resistance figure with earlier publishing
  work and a British SOE connection. They do not bridge that
  individual to the unnumbered Box 373 OSS filing. No employer or
  Allied assignment is transferred to this profile.

The working database has **21,429/23,933 (89.5375%)** with saved
attempts, **668** with verified named employers, **1,544** with
broader verified evidence and **20,136** assessed for archival
follow-up. **2,504** still await a first review. These are working
counts, not a site release.

Private checkpoint: `batch1140-page230-opening.sqlite`. Replay into
a copy of the [page 229 closing checkpoint](research_batch_1139_page229_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page230-opening_batch-1140_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1140_page230_opening.csv
```
