# Batch 1196: page 286 Army and film checkpoint (working data)

The [page 286](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=286)
checkpoint adds **20** first reviews and **3** follow-ups beyond the
[opening documentary review](research_batch_1196_page286_documentary.md).
The new stages add **14** cited claims (**9 high**, **5 qualified medium**).
**23** of the **46** original rows now have reviewed outcomes. **23**
still await a first attempt. The existing Betty Lussier review is retained.

- **Richard H. Lyford:** the [April 1943 American Cinematographer](https://upload.wikimedia.org/wikipedia/commons/a/a8/American_cinematographer._%28Vol._24%2C_1943%29_%28IA_americancinemato24unse%29.pdf#page=158)
  documents his progression from amateur filmmaking to **Disney Studio**
  and then Army photography. The [Amateur Movie Database](https://www.amateurcinema.org/index.php/filmmaker/richard-h.-lyford)
  corroborates his animation role and distinguishes Amateur Cinema League
  activity. The matched December 1941 Army card is identity and chronology
  evidence, not the source that names the employer. Disney is the last
  identifiable civilian employer before the Army, not immediately before OSS.
- **Peter K. Lutken Jr.:** the [publisher’s description of his memoir](https://www.ubcpress.ca/a-thousand-places-left-behind)
  explicitly sequences U.S. Coast Artillery, British **V Force** and then
  OSS. The [U.S. Army history](https://arsof-history.org/articles/pdf/v4n3_myitkyina_part_2.pdf#page=10)
  corroborates the OSS assignment; no exact transfer date or civilian
  employer is established. The [1942 fraternity register](https://saearchives.net/wp-content/uploads/2023/10/1942_Aug_the_record_Vol62_No3__.pdf#page=13)
  supplies a historical chapter affiliation and places him at Fort Sheridan
  as a lieutenant. The class marker does not prove graduation.
- Among **21** exact-field Army candidates, **12** were accepted, **7**
  held and **2** rejected. Nine cited categories identify no employer.
  The Army comparison supports the separate LaRue Lutkins and Angelo
  Lygizos outcome without overwriting either. The exact field for
  Richard Lyman retrieved Robert Lyman, and Emil Lustica’s middle
  initials differed. The six common-name Lynch leads are not treated
  as independently corroborated. No pre-OSS role was drawn from the
  1946 records. No physical files were examined.

| Measure | Working count |
| --- | ---: |
| Linked index rows | 23,978 of 23,978 |
| Active profiles | 23,933 |
| Recorded research attempt | 23,710 (99.0682%) |
| Verified named employer | 744 (3.1087%) |
| Verified affiliation | 1,813 (7.5753%) |
| Assessed for archival follow-up | 22,497 (93.9999%) |
| Awaiting first attempt | 223 |
| In progress | 984 |
| Archival-review disposition | 11,893 |
| Potential duplicate groups | 717 |
| Profile conflict flags | 729 |
| Citations / distinct evidence documents | 12,195 / 7,422 |

Whole-database claim grades: **2,113 confirmed**, **6,908 high**,
**4,587 medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The live website remains the [verified page 285 release](release_batch_1195_page285.md).

## Resume

Use private `research/backups/batch1196-page286-army-and-film.sqlite`, or
replay on a copy of the [page 286 documentary checkpoint](research_batch_1196_page286_documentary.md):

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 286 --max-candidates 75
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-army_batch-1196_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1196_page286_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page286-lutken-lyford_batch-1196_2026-12-01.json
```
