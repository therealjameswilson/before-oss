# Batch 1189: page 279 Army checkpoint (working data)

The [printed page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=279)
has **46 original rows** linked to **46 separate profiles**. Original
names were checked against the rendered PDF. This stage records
**17 first reviews** and **18 card decisions**: **10 accepted cards**
for **9 people**, **7 held candidates**, and **1 rejected card**.
The **9 cited occupation categories** include **1 high** and **8
qualified medium** claims. No category names an employer or establishes
the final civilian affiliation before OSS. No physical dossier was
reviewed.

- **Harold A. Lipton:** two separately counted Army Reserve cards agree
  on the initialized name, dated entry and civilian code 0-22. One
  grade field and two outer metadata bytes differ. These support **one**
  qualified “lawyer or judge” occupational category, not a rank,
  specific legal position, or employing institution.
- **Charles R. Lister:** the October 1941 entry supports a high-confidence
  printing/publishing category, but no named printer or publisher.
- **Paige K. Linton:** the Army card says Page and the index preserves
  separate Paige and Page originals; the driving category is withheld.
- **Louis A. Lipkin**, **Joseph J. Liseno**, **Marcizus J. Litivinos**,
  **Earl G. Little**, **Robert T. Little**, and **William A. Little** were
  held for a separate naming or identity check rather than assigned a
  namesake's occupation. The **John F. Lister** card candidate was
  rejected because both names differ materially; the conflict is
  recorded for archival follow-up.

Page dispositions: **9 occupation only**, **7 identity review**, **1
conflict**, **1 previously verified named employer (Ralph Linton)**,
and **28 awaiting first review**. The whole working database records:

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| Recorded first review | 23,436 (97.9234%) |
| Verified named employer | 730 (3.0502%) |
| Verified affiliation | 1,777 (7.4249%) |
| Assessed for archival follow-up | 22,201 (92.7631%) |
| Awaiting first attempt | 497 |
| In progress | 1,026 |
| Archival-review disposition | 11,842 |

Whole-database claims: **2,112 confirmed**, **6,842 high**, **4,545
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity and foreign keys passed. The public statistics remain
those of the [verified page 278 release](release_batch_1188_page278.md).

## Resume

Use the private `research/backups/batch1189-page279-army-working.sqlite`,
or replay onto a copy of the [page 278 checkpoint](research_batch_1188_page278_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page279-army_batch-1189_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1189_page279_army.csv
```

The [first documentary checkpoint](research_batch_1189_page279_documentary.md)
continues this stage. Keep candidate aliases and military code labels
distinct from verified dates and employers.
