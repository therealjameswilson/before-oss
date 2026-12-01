# Batch 1193: page 283 closeout

All **46** [printed rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=283)
remain distinct profiles with a reviewed outcome. The batch consists
of **44** first reviews and retains the existing Louis Lostfogel and
Stanley P. Lovell outcomes. The printed name columns were checked
against the facsimile. The new evidence contains **18** claims
(**11 high**, **7 visibly qualified medium**).

- **Vincent Lossowski:** [NYU’s archival finding aid](https://findingaids.library.nyu.edu/tamwag/alba_071/)
  documents the captain’s 1939 work at a Bronx electrical factory and
  subsequent Coast Guard service. A [1939 newspaper](https://www.marxists.org/history/usa/pubs/dailyworker/1939/v16-n214-sep-07-1939-DW-Q.pdf#page=3)
  independently confirms the strike and factory spelling, **Burndy
  Engineering Company**. The NYU form **Brundy** is preserved
  separately. The paper does not name Lossowski, and the NYU source
  does not identify his specific Bronx job duties. The ungraded
  Lossowski filing remains distinct and has no inherited claims.
- **Richard Jewett Lougee:** [Dartmouth’s 1939 report](https://archive.dartmouthalumnimagazine.com/article/1939/10/1/1888)
  names him as head of Colby’s Geology Department; the [memorial](https://archive.dartmouthalumnimagazine.com/article/1960/7/1/deaths)
  connects the same graduate with earlier Dartmouth teaching and
  wartime OSS analysis. American Geographical Society research is
  recorded as affiliation, not as a proved paid job.
- **Frank Lorimer** and **Gordon Loud** have documented earlier employers
  at American University and the Oriental Institute, respectively.
  See the [initial documentary review](research_batch_1193_page283_documentary.md).
  Loud’s Atlantic Refining offer came at war’s end and does not
  qualify for the Oil Companies category.
- **Edwin Lord:** government histories corroborate the name and OSS
  grade. A contemporary family narrative reports the Norfolk
  Aberfoyle presidency and a War Department posting, but neither
  tenure has independent appointment evidence and both remain leads.
  **Cynthia W. Lovelock:** the [New Zealand national biography](https://teara.govt.nz/en/biographies/4l14/lovelock-john-edward)
  records wartime hospital work and OSS service but does not date or
  sequence the two. **Ferne Losby’s** branch-history item is a pull
  pointer; a redirect prevented verification of the underlying page.
- The **16** protected-field Army reviews yielded **9 accepted
  identities**, **5 holds**, and **2 rejected matches**. Eight coded
  categories are recorded; none supplies a named school, firm, farm,
  railroad or department. The 5-02 record for **Nicos C. Los** is not
  silently mapped to 7-02 or 9-02.

Page outcomes: **22** identity reviews, **9** occupation or other
non-employer dispositions, **6** archival referrals, **4** new
documented earlier employers, **2** timing reviews, **2** conflicts
and **1** existing verified-employer outcome. No physical files
were examined.

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,599 (98.6044%) |
| Verified named employer | 738 (3.0836%) |
| Verified affiliation | 1,799 (7.5168%) |
| Assessed for archival follow-up | 22,391 (93.5570%) |
| Awaiting first attempt | 334 |
| In progress | 984 |
| Archival-review disposition | 11,870 |
| Potential duplicate groups | 717 |
| Citations / distinct evidence documents | 12,125 / 7,374 |

Whole-database claim grades: **2,112 confirmed**, **6,875 high**,
**4,569 medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity, foreign keys, the 200-profile structural audit,
**801** Python tests and the **67**-asset local manifest check passed.
All **23,933** static profiles matched the public data. **78**
browser checks, including **30** accessibility checks, passed.
Internal links resolved across **25,888** HTML files. **54,429**
external URLs were inventoried, not all fetched. No unexpected
full protected identifier appeared among **25,960** public artifacts.

## Resume

Use private `research/backups/batch1193-page283-final.sqlite` or replay
on a copy of the [page 283 documentary checkpoint](research_batch_1193_page283_documentary.md).
The protected comparison and the original Army ZIP remain private.

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 283 --max-candidates 75
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page283-army_batch-1193_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1193_page283_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page283-targets_batch-1193_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page283-closeout_batch-1193_2026-12-01.json
```

See the [verified release](release_batch_1193_page283.md) and
[page 284 documentary checkpoint](research_batch_1194_page284_documentary.md).
