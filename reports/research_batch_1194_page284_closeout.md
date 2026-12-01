# Batch 1194: page 284 closeout

All **46** [printed rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=284)
have reviewed outcomes on **46** distinct profiles. The batch records
**44** first reviews, **2** evidence follow-ups, and **17** claims
(**11 high**, **6 visibly qualified medium**). The two Albert L. Lowe
filings stay separate; the printed suffix, rank, and protected fields
do not support merging them.

- **Pardee Lowe:** [Hoover’s finding aid](https://oac.cdlib.org/findaid/ark:/13030/kt1h4nd95j)
  documents Wah Chang Trading Corporation as his last identifiable
  civilian employer before Army entry in July 1942. It is not shown to be
  his immediate pre-OSS affiliation. His research for Richard LaPiere,
  Institute of Pacific Relations work, and schooling are separate entries.
- **Dyno Lowenstein:** His OSS debrief and [Peter Pirker’s research](https://www.uibk.ac.at/media/filer_public/7d/ca/7dcacd69-c231-4c79-b667-a26d0b366c63/der_sommer_des_europaischen_widerstands.pdf#page=2)
  distinguish refugee assistance, education, and Army entry before his
  May 1943 OSS application. The Army comparison does not resolve his
  immediate affiliation.
- **LeRoy E. Luberg:** [University of Wisconsin–River Falls](https://www.uwrf.edu/alumni/distinguished-alumni-recipients)
  records his principalship at West Junior High School in Madison in
  the late 1920s. His later university office is not pre-OSS evidence.
- **Leo Loxterkamp:** A [1938 Creighton alumni notice](https://cdr.creighton.edu/server/api/core/bitstreams/d571ca61-71de-482d-897f-0e2abd5d5afe/content#page=14)
  names a Railroad Retirement Board official who was studying law. It
  does not link that person to the indexed major; the candidate job is
  not assigned to the profile.
- **Army comparisons:** **19** protected-field decisions: **10 accepted**
  (including two follow-ups), **7 held**, **2 rejected**. Seven coded
  occupations were cited; none identifies a specific employer. The
  accepted Hong S. Loy and Ying S. Loy comparisons remain separate.

Page dispositions: **25** identity reviews, **8** archival referrals,
**8** occupation or other non-employer outcomes, **2** conflicts,
**1** documented earlier employer, and **2** verified employer
outcomes (including Lawrence's retained outcome). No physical files
were examined in this batch.

| Measure | Count |
| --- | ---: |
| Linked index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,643 (98.7883%) |
| Verified named employer | 740 (3.0920%) |
| Verified affiliation | 1,803 (7.5335%) |
| Assessed for archival follow-up | 22,435 (93.7409%) |
| Awaiting first attempt | 290 |
| In progress | 984 |
| Archival-review disposition | 11,877 |
| Potential duplicate groups | 717 |
| Profile conflict flags | 725 |
| Citations / distinct evidence documents | 12,145 / 7,389 |

Claim grades: **2,112 confirmed**, **6,886 high**, **4,575 medium**,
**535 low**, **513 conflicting**, and **5 unresolved**. SQLite integrity,
foreign keys, the 200-profile structural audit, **805** Python tests,
and the **67**-asset local manifest check passed. All **23,933** static
profiles matched the public data. **78** browser checks passed, including
**30** accessibility checks. Internal links resolved across **25,892**
HTML files; **54,437** distinct external URLs were inventoried, not all
fetched. No unexpected protected identifier appeared in **25,964**
public artifacts.

## Resume

Use private `research/backups/batch1194-page284-final.sqlite`, or replay
on a copy of the [documentary checkpoint](research_batch_1194_page284_documentary.md).
The protected comparison and pinned Army ZIP remain private.

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 284 --max-candidates 75
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page284-army_batch-1194_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1194_page284_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page284-closeout_batch-1194_2026-12-01.json
```

See the [verified public release](release_batch_1194_page284.md) and
the [page 285 documentary checkpoint](research_batch_1195_page285_documentary.md).
