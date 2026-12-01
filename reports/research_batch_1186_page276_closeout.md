# Batch 1186: page 276 closeout

All **46** [page 276 originals](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=276)
are preserved and linked to **46** profiles, each with a recorded outcome.
This batch records **45 first reviews**, **1 follow-up** for Wilmarth S.
Lewis, and **14 cited claims** (**9 high**, **5 medium**). It supersedes
the [opening checkpoint](research_batch_1186_page276_opening.md).

- [La Repubblica](https://www.repubblica.it/cronaca/2019/03/24/news/world_war_two_italy_the_lost_platoon-222381822/amp/)
  names **Home Comfort Insulation** as **Joseph A. Libardi’s** pre-service
  employer. The [West Stockbridge account](https://thelocalyokel.org/wp-content/uploads/2021/10/LYokel-October-2021-web.pdf#page=16)
  dates his Army draft to October 1942, and
  [Syracuse](https://ivmf.syracuse.edu/2017/05/26/memorial-day-message-from-dr-mike-haynie/)
  corroborates name, grade, wartime service and locality. Only the first
  source names the firm. The job remains qualified and separate from his
  Army assignment; it does not enter default employer counts. The
  historical firm is not merged with a modern namesake.
- The printed field for **Charles J. Liarakos** retrieves a different
  person. A separately searched exact-name card accords with the
  [Buffalo News account](https://www.legacy.com/us/obituaries/buffalonews/name/charles-liarakos-obituary?id=6486947)
  and [Operational Groups roster](https://ossog.info/personnel.html).
  Its pattern/model-making occupation is a qualified claim with no
  employer. The conflicting printed field is preserved. The separate
  **Charles J. Liangos** card supports a broader metal-fabrication
  category, not the same occupation or person.
- **Wilmarth Lewis** has a strongly date-bounded federal predecessor
  assignment, not a private job. **Jean L’Herminier’s** French Navy
  commands are documented without asserting an OSS transfer. These
  findings and locators are detailed in the opening checkpoint.
- Four exact Army candidates were accepted, three held for further
  identification, and two rejected. No claims are transferred to either
  **Edgar S. Lewis** filing or between the separate **Harry** and
  **Henry J. Lichtenberger** records. The six exact and five padded
  nonhits establish the limits of the comparison, not absence of
  service. All 46 original name rows were visually checked.

Page dispositions: **30 identity referrals**, **8 archival referrals**,
**4 occupational-category outcomes**, **2 conflicts**, **1 temporal
referral** and **1 completed follow-up**. No physical dossier was examined.

| Measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 (100%) |
| Active profiles | 23,933 |
| Recorded first review | 23,328 (97.4721%) |
| Verified named employer | 729 (3.0460%) |
| Verified affiliation | 1,767 (7.3831%) |
| Assessed for archival follow-up | 22,104 (92.3578%) |
| Not yet attempted | 605 |
| In progress | 1,026 |
| Archival-review disposition | 11,829 |
| Possible duplicate groups | 717 |
| Citations / distinct evidence documents | 11,961 / 7,250 |

Whole-database claims: **2,107 confirmed**, **6,833 high**,
**4,510 medium**, **535 low**, **513 conflicting** and **5 unresolved**.
The SQLite integrity and foreign-key checks and the 200-profile
structural audit passed.

All **773 Python tests** and **78 release browser checks** passed,
including **30 axe accessibility checks**. The project-path build
verified **23,933** direct profiles and internal links across **25,871**
HTML pages. **54,361** distinct external URLs were inventoried, not
all fetched. All **67** release-manifest assets matched, and the
identifier audit found zero unexpected full protected identifiers
across **25,943** public artifacts.

## Resume

Use the private checkpoint `research/backups/batch1186-page276-final.sqlite`.
To replay, copy the [opening checkpoint database](research_batch_1186_page276_opening.md)
and import in order:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page276-army_batch-1186_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1186_page276_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page276-closeout_batch-1186_2026-12-01.json
```

Continue with page 277. The 15 exact Army candidate leads there still
require individual decisions, and a first attempt is not the same as
a verified identity, employer, or completed archival review.
