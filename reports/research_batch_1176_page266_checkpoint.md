# Batch 1176: page 266 working checkpoint

The [page 266](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=266)
checkpoint saves **24** first reviews and **19** cited claims (**5 high**,
**14 medium**). **22** original entries still need a first review. The
live site remains on the [verified page 265 release](release_batch_1175_page265.md).

- The **20** exact-field Army returns were reviewed individually: **15**
  occupation or student observations, **2** different-name rejections,
  **2** spacing-only identity referrals, and **1** confirmed field and
  name with a **June 1946** Army card that cannot prove pre-OSS work.
  The combined filling-station/parking-lot category for **Raymond
  Lapalme** does not identify an oil-company employer.
- **Durfee Larson** is named principal of Minden High School in the
  [1934–35 Nebraska education directory](https://govdocs.nebraska.gov/epubs/E2200/D001-193435.pdf#page=38).
  The period role is documented for the candidate, not independently
  matched to the OSS lieutenant. **Flemming B. Larsen** similarly has a
  documented [1940 Danish War Ministry appointment](https://www.rosekamp.dk/Kraks_BB_1957/L.htm)
  for a candidate; the OSS bridge is still missing.
- The **Frances F. Lanza** candidate attended Bryn Mawr and reportedly
  worked at the Department of Justice during the war, according to
  [Marco Dorigatti's published chapter](https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/94/77/2020719477/2020719477.pdf#page=90).
  No source establishes that the Department role preceded OSS. For
  **Angelo Lanza di Trabi**, an OSS memorandum quoted in a scholarly
  history gives the expanded spelling **Trabia**. Neither an antifascist
  society contact nor the other Lanza's work is treated as his employer.

The working database has **23,978/23,978** original rows and **23,933**
active profiles. **22,898 (95.6754%)** have a recorded attempt,
**720 (3.0084%)** a verified named employer, **1,740 (7.2703%)**
a verified affiliation, and **21,679 (90.5820%)** an archival follow-up
assessment. **1,035** have no first attempt. Claims: **2,105 confirmed**,
**6,775 high**, **4,434 medium**, **535 low**, **513 conflicting**,
**5 unresolved**. The database has **11,709** citations and **7,068**
distinct documents.

## Resume

Use the SQLite-validated private backup
`research/backups/batch1176-page266-working.sqlite` in the active
private workspace. To replay on a copy of the page 265 release database:

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 266
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page266-army_batch-1176_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1176_page266_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page266-documentary_batch-1176_2026-11-30.json
```

Continue with the remaining **22** page 266 first reviews. Check the
Northern European names in original records without assuming nationality.
