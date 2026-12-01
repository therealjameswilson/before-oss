# Batch 1177: page 267 working checkpoint

This checkpoint adds **17** first reviews and **12** cited medium-confidence
claims on [page 267](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=267).
The page has **46** original index rows for **45** linked profiles. **28**
profiles still await first review. The published site is
[verified through the page 266 release](release_batch_1176_page266.md).

- Both **Reynold W. Larson** source rows remain searchable from the same
  profile. The names, indexed protected fields and Army Reserve entry agree.
  The citation locates both original rows and the one driver category
  is counted once. No employer or specific vehicle follows from the category.
- **Clinton B. Laughead Jr.** and **Clinton Langhead** still have separate
  profiles. The shared field cannot assign one person's Army record to
  either OSS filing without signed documents. **Robert M. Larson**'s
  Army entry omits the printed M. and contributes no work category.
- **John J. Lasko** has an Army-entry lawyer-or-judge category. That
  does not decide which job he held or name a court or employer.
  Other entries yield sawmill, driving, metalwork, study or insurance
  categories, each with bounded chronology and no implied employer.
- The [Jane Latta obituary](https://www.legacy.com/us/obituaries/dailylocal/name/jane-latta-obituary?id=12599447)
  identifies her OSS photography-lab work and earlier education.
  The [1946 photography feature](https://www.usmodernist.org/HG/HG-1946-10.pdf#page=183)
  independently confirms the photographic career, not her start date.
  United Fruit was postwar and is excluded. The
  [Hungarian Film Archive's Aladár László](https://nfi.hu/en/film-archive/research-education/hungarica-research/hungarians-in-global-film-production/laszlo-aladar-1896-1958.html)
  remains a playwright candidate, not a verified studio employee.
  **Robert LaSalle** is identified in wartime Marine histories; an
  earlier posting and civilian employer remain open.

The working database preserves **23,978/23,978** index rows and **23,933**
active profiles. Recorded attempt: **22,937 (95.8384%)**. Verified named
employer: **720 (3.0084%)**. Verified affiliation: **1,741 (7.2745%)**.
Archival follow-up assessed: **21,713 (90.7241%)**; **11,761** have
archival-review disposition. **996** profiles have no first attempt.
The checkpoint has **11,737** citations and **7,089** distinct source
documents. Claims: **2,105 confirmed**, **6,777 high**, **4,446 medium**,
**535 low**, **513 conflicting**, **5 unresolved**.

SQLite integrity and foreign-key checks passed, along with all **722**
Python tests, including the repeat-filing and chronology regressions.

## Resume

Use the SQLite-validated private backup
`research/backups/batch1177-page267-working.sqlite` in the active
private workspace. To replay on a copy of the page 266 release:

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 267
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page267-army_batch-1177_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1177_page267_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page267-documentary_batch-1177_2026-11-30.json
```

Continue with the remaining **28** first reviews. Row 2's multi-part
given name is outside the bounded literal Army census, not a negative
Army result. Row 14's shortened-field candidate is comparison-only;
verify spelling, field and chronology independently. Keep Edmund J.
Laudie and the page 268 near-name filing separate pending primary evidence.
