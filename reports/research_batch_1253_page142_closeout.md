# Batch 1253: Page 142 closeout

This checkpoint records the final **29** first source inspections on
page 142 and **2** cited findings (**1 high**, **1 medium**). All **46**
printed rows and active profiles on the page have a documented first
inspection. This is not a claim that their prehistories are complete.

- **Arnold Douglas Fawcus:** An [Army historical
  study](https://cgsc.contentdm.oclc.org/digital/api/collection/p4013coll8/id/4458/download#page=32)
  describes Fawcus helping organize the February 1942 mountain
  ski-instructors’ school. The [1942 Yosemite
  Sentinel](https://www.yosemite.ca.us/library/yosemite_sentinel/1942.pdf#page=12)
  documents his Army ski-manual assignment, and the [OSS photograph
  history](https://libertysquarephoto.com/2023/02/17/shadow-warriors/)
  identifies the full name and places the Army work before OSS. No
  exact transition date, last Army billet, or civilian Yosemite
  employer was established.
- **Sonja Faust:** Her [obituary](https://www.newtownbee.com/04182016/sonja-faust-liljengren/)
  reports graduation from Bassick High School in 1944 and wartime OSS
  work in Washington. Her exact OSS start and college attendance dates
  are not given. Bassick is a qualified educational affiliation,
  not a job. Her later employer was not used. The [Bridgeport
  archive](https://bportlibrary.org/hc/wp-content/uploads/BHC-MSS-0163-World-War-II-Collection.pdf#page=4)
  provides a lead to the original wartime student records.
- **Separate originals:** The [Marine Corps
  history](https://www.ibiblio.org/hyperwar/USMC/USMC-OSS/USMC-OSS-11.html)
  corroborates the naval petty officer Roger Faucher during OSS service.
  It does not establish his earlier assignment or identify the adjacent
  ungraded filing as the same man. Both Robert W. Feeney filings and
  both Leon Feldman filings were also kept separate. Saved newspaper
  pointers were not counted as inspected. No original A1-224 personnel
  dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,704 / 23,933 |
| First-inspection gaps overall / page 142 / page 143 | 229 / 0 / 44 |
| Profiles with verified employment or self-employment | 776 |
| Profiles with verified affiliation or status | 1,932 |
| Profiles assessed for archival follow-up | 23,715 |
| Citation records / unique source documents | 13,052 / 8,084 |

All **860** Python tests passed. Replay, SQLite integrity, foreign-key,
claim-level citation and protected-field checks passed. See the
[coverage report](research_coverage.md) for exact confidence and status
totals. The public site was not rebuilt or deployed for this checkpoint.

Verified Army name and field comparisons are available for page 143.
With the private Batch 1253 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 143 --limit 46
```
