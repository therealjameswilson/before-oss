# Batch 1181: page 271 closeout

All **46** profiles on [printed page 271](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=271)
received individual follow-up reviews. **44** moved beyond earlier
discovery-only records; the other **2** received documentary additions.
The batch adds **13 cited claims** (**4 high**, **9 medium**) and
supersedes its [opening checkpoint](research_batch_1181_page271_opening.md).
No first-attempt counts changed; all of these people were already counted.

## Findings and limits

- **Otto Leichter** edited economic and labor coverage at Vienna's
  **Arbeiter-Zeitung** from 1925 to 1934. The [University of Graz bibliography](https://agso.uni-graz.at/archive/webarchiv/agsoe02/bestand/09_agsoe/09bib.htm)
  and [City of Vienna record](https://presse.wien.gv.at/2009/10/15/ehrenmedaille-in-gold-der-stadt-wien-fuer-henry-und-franz-leichter)
  anchor the named job. The separately documented editorial roles do
  not establish pay or his last pre-OSS job. The 1944 OSS finding-aid
  mention is not proof of a first formal appointment.
- The [College of Charleston archive](https://speccoll.cofc.edu/wp-content/uploads/2019/04/LegendreFA03-21-17.pdf#page=34)
  documents **Gertrude Sanford Legendre's** 1931–32 expedition work for the
  **American Museum of Natural History** separately from her earlier
  Abyssinia expedition. Specimen collecting does not establish a museum
  salary or staff appointment.
- The [AFI film record](https://catalog.afi.com/Catalog/moviedetails/27149)
  confirms **Herbert I. Leeds's** January 1942 directing credit, not that
  the film director is the indexed person or was a studio employee.
  Dartmouth's [1945 directory](https://archive.dartmouthalumnimagazine.com/article/1945/8/1/dartmouth-war-directory)
  gives **Luther L. Leeger** as Army; his original identity and earlier
  attendance and service dates remain to be checked.
- Eight Army categories are qualified, including **Morton H. Leeds** in
  automobile manufacturing and **Norman H. Lehr** in the combined
  accountant/auditor category. Neither names a firm. The two original
  **Herbert P. Lefler** rows remain separate; the shipping-and-receiving
  category applies only to the exact-field match. The **Leiberger /
  Lieberger** and **Lecalvez / Legalvez** pairs remain separate too.
- Four exact-field returns have incompatible names. A spacing variant
  and a common-name match also require further identity work. No job or
  school was transferred from any of those six leads.

Page outcomes: **1 documented earlier employer**, **8 occupation only**,
**4 conflicts**, **26 identity referrals**, and **7 archival referrals**.
No physical personnel file was inspected. The 46 printed names were
visually checked using a crop without protected fields.

## Coverage

| Measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,101 (96.5236%) |
| Profiles with a verified named employer | 725 (3.0293%) |
| Profiles with a verified affiliation | 1,753 (7.3246%) |
| Profiles assessed for archival follow-up | 21,902 (91.5138%) |
| Profiles not yet attempted | 832 |
| Profiles still in progress | 1,026 |
| Profiles with archival-review disposition | 11,788 |
| Citations / distinct evidence documents | 11,856 / 7,174 |

Whole-database claims: **2,107 confirmed**, **6,799 high**, **4,475
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The SQLite integrity and foreign-key checks and the **200-profile**
structural audit passed. The audit does not infer gender from names.

All **749 Python tests** and **78 browser checks**, including **30 axe
checks**, passed. The production build generated **25,857 pages** and
checked **23,933** direct profiles. All internal links resolved;
**54,301** distinct external URLs were inventoried, not all fetched.
The independent scan found zero unexpected full protected identifiers
across **25,929** public artifacts.

## Resume

Use private `research/backups/batch1181-page271-final.sqlite`. To replay
on a copy of the [opening checkpoint](research_batch_1181_page271_opening.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page271-army_batch-1181_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1181_page271_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page271-closeout_batch-1181_2026-11-30.json
```

Continue the unattempted profiles on page 272. An attempted profile
is not necessarily a resolved identity, verified employer, or completed
physical archival review.
