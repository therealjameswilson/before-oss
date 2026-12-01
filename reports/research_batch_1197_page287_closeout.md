# Batch 1197: page 287 closeout

All **46** [printed index rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=287)
remain distinct, with **45** first reviews and **1** documentary
follow-up. The batch added **10 cited claims**: **4 high**, **5
qualified medium**, and **1 explicitly conflicting**. Elizabeth P.
MacDonald’s earlier review remains. The name columns were checked
against the facsimile; no physical dossier was examined.

- **Donald R. MacAfee** worked as a consular clerk at the American
  Consulate General in Marseille. A [contemporary Foreign Service account](https://afsa.org/sites/default/files/fsj-1944-06-june_0.pdf#page=13)
  names the post and role. A separate 1944 Army award provides wartime
  identity and dating, not proof of a direct transfer. See the
  [Army and Foreign Service checkpoint](research_batch_1197_page287_army_and_foreign_service.md).
- **Alastair MacBain** is named as an assistant crew coach at Columbia
  in the [official 1940 regatta program](https://exhibits.archives.marist.edu/files/original/c6e896a2efa97415f9274119f122bbe2333a904f.pdf#page=12).
  His studies and his later coaching are separate. The Columbia crew
  records do not establish the OSS identity of Gavin K. MacBain.
  **Achille Maccarone’s** civilian coal-mine and steel-mill work is
  documented without a named company. See the
  [documentary checkpoint](research_batch_1197_page287_documentary.md).
- **Louise A. L. Lyon:** the likely match’s [obituary](https://www.legacy.com/us/obituaries/washingtonpost/name/louise-lyon-obituary?id=5979206)
  describes earlier secretarial and administrative work without
  naming employers. The obituary also reports a 1940 federal housing
  job offer under an agency name that dates to
  [Executive Order 9070 in February 1942](https://www.govinfo.gov/content/pkg/FR-1942-02-26/pdf/FR-1942-02-26.pdf#page=1).
  The site exposes the discrepancy; it does not assume an earlier
  agency, acceptance of the offer or an immediate transfer.
- Two ungraded **John P. Macaulay/Macauley** originals share a
  protected field and retain a possible-duplicate label. The
  separately numbered **John P. Macauley** with the printed WO JG
  grade is classified as a warrant officer, not a commissioned
  officer, and is not grouped with them. No job or service date is
  assigned by this classification.
- The Army comparison decided **16** exact-field candidates
  (**5 accepted**, **11 held**). Four earlier Army occupational
  categories were published with qualifications, not as employers.
  The Charles J. Lynn padded-only lead and the uncorroborated Olga
  C. MacDonald directory lead remain outside the claims.

Page dispositions: **31** identity reviews, **1** temporal review,
**6** archival reviews, **5** occupation-only outcomes, **2**
documented earlier employer outcomes and **1** verified employer
outcome (the existing MacDonald review).

| Coverage | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,778 / 23,933 (99.3524%) |
| Verified named employer | 747 / 23,933 (3.1212%) |
| Verified affiliation | 1,818 / 23,933 (7.5962%) |
| Assessed for archival follow-up | 22,562 / 23,933 (94.2715%) |

The complete working queue has **155** not started, **984** in progress,
**282** candidate found, **3,701** need identity review, **256** need
temporal review, **551** verified employer found, **436** documented
earlier employer, **3,498** occupation only, **646** conflicting sources,
**1,156** no reliable result after protocol, **2** blocked by source
access, **11,904** require archival review, and **362** marked completed.
Recorded attempts are not complete prehistories.

There are **717** possible duplicate groups, **729** profile conflict
flags, **12,243** citations and **7,459** distinct evidence documents.
Whole-database claim grades: **2,113 confirmed**, **6,918 high**,
**4,593 medium**, **535 low**, **514 conflicting** and **5 unresolved**.
The one new conflict is a claim-level chronology dispute, not a
change to the profile-level conflict-status count.

SQLite integrity, foreign keys, the 200-profile structural audit,
**821** Python tests, and local verification of the **67** manifest
assets passed. The built site matches **23,933** static profiles
and retains **8** former routes. It passed **78** browser checks,
including **30** accessibility checks, and all internal links resolved
across **25,904** HTML files. The **54,480** distinct external URLs
were inventoried, not all fetched. The redaction audit found no
unexpected full protected identifiers in **25,976** public artifacts.
A first build exhausted local disk space; the rerun passed after
four replaceable temporary research downloads were removed.

## Resume

Use private `research/backups/batch1197-page287-final.sqlite`, or
replay the closeout on the [Army and Foreign Service checkpoint](research_batch_1197_page287_army_and_foreign_service.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page287-closeout_batch-1197_2026-12-01.json
python3 -m oss_research --db CHECKPOINT build-public-data
```

Outstanding first-review rows are on pages **150 (43)**, **151 (45)**,
**152 (44)** and **444 (23)**. Start with page 150 and retain the
separate queue for the already attempted but unfinished profiles.
See the [verified public release](release_batch_1197_page287.md).
