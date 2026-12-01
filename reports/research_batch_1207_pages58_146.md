# Batch 1207: source-inspection closeout on pages 58 and 146

This checkpoint records **28** individual source inspections: the remaining
**27** on printed page 146 and the remaining **1** on page 58. A recorded
inspection does not mean identification, a completed prehistory, or physical
file access. It records the source comparison, what it can and cannot support,
and the next archival action. No new employer or affiliation claims were made.

- **Clyde C. Bryant Jr.** (p. 58, row 25, Box 89): the rendered original
  confirms the surname and junior designation. A fresh comparison against
  the pinned Army file confirms that the exact nonshared field retrieves one
  record with a different given and family name. Rejected that candidate;
  retained the conflict for the signed-dossier review, transferring no
  service or occupational details.
- **Jimmy Fiorelli**: an Army name agreement required zero-padding and the
  record dates to October 12, 1945, after OSS dissolution. No earlier role
  can be established from it. Kept the printed name and did not expand it.
- **Galen M. Fisher**: the [November 1942 Pacific Citizen](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2325_Nov_19_1942.pdf#page=2)
  documents a Galen Fisher’s Fair Play committee role, but the consulted
  sources do not establish his identity against the ungraded OSS filing or
  show that the role preceded his first OSS service. The candidate affiliation
  is not attached to the profile. Likewise, a [postwar government catalogue](https://www.govinfo.gov/content/pkg/GOVPUB-GP3-36c00389a6d3dba36f8e0faf8e30cebc/pdf/GOVPUB-GP3-36c00389a6d3dba36f8e0faf8e30cebc.pdf#page=168)
  crediting Andre L. Fiot is not evidence of his pre-OSS employer.
- **William T. Finger**: `MoMM3` is the unambiguous compact form of
  Motor Machinist’s Mate Third Class, supported by the
  [Navy administrative history](https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/n/negro-navy-1947-adminhist84.html).
  The same documented rule reclassified **8** source rows and **8** previously
  unclassified single-row profiles. `MOMMI` remains unexpanded; raw index
  cells are unchanged. The role, vessel and transfer date before OSS are
  not established by the printed rating.

All **46** originals on page 146 now have a recorded source inspection.
Its current dispositions are **31** identity review, **7** archival review,
**3** conflict, **3** occupation only, **1** documented earlier employer,
and **1** verified employer. No physical dossiers were inspected. The
earliest page with gaps is now page **121** (**42** profiles).

| Measure | Working checkpoint |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,757 / 23,933 |
| Verified named employer | 752 / 23,933 |
| Verified affiliation or status | 1,837 / 23,933 |
| Assessed for archival follow-up | 22,821 / 23,933 |

**1,176** profiles lack a recorded source inspection. Working dispositions:
**552** verified employer, **440** documented earlier employer, **3,534**
occupation only, **362** completed, **1,150** no reliable result after protocol,
**11,962** archival review, **3,863** identity review, **258** temporal review,
**654** conflicting sources, **2** blocked by source access, **255** candidate
found, **901** in progress, and **0** not started. Claim grades remain
**2,113** confirmed, **6,947** high, **4,639** medium, **535** low, **514**
conflicting, and **5** unresolved. There are **717** possible duplicate groups,
**737** conflict flags, **12,410** source citation records, **7,577** unique
source documents, and **36,811** claim-to-source links.

SQLite integrity and foreign keys passed, and the before/after raw-row check
found no changes. A second classification pass proposed zero changes. The
first Python test run hit transient SQLite I/O errors; all **853** tests
passed on rerun. This checkpoint is not a new Pages build or deployment.

## Resume

Use private `research/backups/batch1207-pages58-146-closed.sqlite`, or replay
on a copy of the Batch 1206 Fine checkpoint using the rank rule in this commit:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page146-closeout_batch-1207_2026-12-01.json
python3 -m oss_research --db CHECKPOINT refresh-classifications
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page58-bryant_batch-1207_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1207_page58_bryant.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 121 --limit 50
```
