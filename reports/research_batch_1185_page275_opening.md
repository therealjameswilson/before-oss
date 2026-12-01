# Batch 1185: page 275 working checkpoint

This unpublished checkpoint adds **2 first reviews** and **6 cited
claims** (**5 high**, **1 medium**). **44** of the 46 printed entries
still await a first review.

- The [Walter J. Levy papers](https://archiveswest.orbiscascade.org/ark:80444/xv656353)
  name **Walter James Levy** as a petroleum writer at **Fortune** after
  emigrating in 1941, before his documented 1942 OSS appointment.
  That is the nearest named affiliation in the archival chronology.
  **Petroleum Press Service** in London is his separately documented
  earlier workplace. Both are publications, so neither puts him on
  the Oil Companies list. A [scholarly study](https://www.cambridge.org/core/journals/business-history-review/article/squabbling-sisters-multinational-companies-and-middle-east-oil-prices/4354848B3A339EF041BD95627D9DC571)
  independently documents his connection to OSS. Nitze’s grade
  recollection is postwar context, not an appointment record.
- The [CAA memorial](https://www.collegeart.org/pdf/caa-news-print-archive/caa-news-01-90.pdf#page=4)
  names **George Levitine’s** Paris schools. It and the
  [Washington Post obituary](https://www.washingtonpost.com/archive/local/1989/09/03/george-levitine-dies-at-73/3c9614ba-86a5-4d8e-8498-f370efd3fc75/)
  place French Army service before his move to the United States.
  U.S. Army service is qualified since no first unit or transfer date
  was established. The schools are not employers, and the separate
  **George Levetine** filing on page 274 did not receive the evidence.

The working database has **23,240/23,933 (97.1044%)** profiles with a
recorded attempt, **728 (3.0418%)** with a verified named employer,
**1,760 (7.3539%)** with a verified affiliation, and **22,021 (92.0110%)**
assessed for archival follow-up. **693** have no first attempt. All
**23,978** printed rows remain linked. SQLite integrity and foreign
keys and the two checkpoint regression tests passed.

The original names were checked in a crop without protected values.
The pinned Army release yielded **10** exact-field candidates for
separate review, not accepted identities or verified occupations.
The working checkpoint also corrects the author of the 1990 CAA
memorial to Doug Farquhar. No prior research outcome changed when the
page 274 evidence was reimported with the byline correction.

Use the private backup `research/backups/batch1185-page275-working.sqlite`.
To replay on a copy of the [page 274 final database](research_batch_1184_page274_closeout.md):

```sh
# The first import reapplies the corrected source byline to an earlier checkpoint.
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page274-closeout_batch-1184_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page275-opening_batch-1185_2026-12-01.json
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 275 --max-candidates 20
```

Continue the other 44 entries. The two Ira N. Levy and two Stuart M.
Levine originals require separate adjudication.
