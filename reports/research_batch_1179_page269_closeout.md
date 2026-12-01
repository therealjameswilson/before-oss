# Batch 1179: page 269 closeout

All **46** profiles on [page 269](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=269)
have individual documented outcomes. **45** received a first review;
Joseph Lazarsky was already reviewed. The batch adds **13** cited claims:
**6 high** and **7 medium**. This supersedes the
[documentary checkpoint](research_batch_1179_page269_checkpoint.md).

## Findings and limits

- **Lewis Leary** taught at the **American University of Beirut** in the
  late 1920s and was an **English professor at the University of Miami** when
  he edited the first issue of **Tequesta** in 1941. [Walhout, p. 21](https://api.pageplace.de/preview/DT0400.9780755634156_A40252179/preview-9780755634156_A40252179.pdf#page=28)
  and the [journal's anniversary history](https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00050/00090_1.pdf#page=73)
  document the teaching; the [original masthead](https://ufdcimages.uflib.ufl.edu/UF/00/10/14/46/00001/00041_1.pdf#page=1)
  documents the editorship. No separate journal salary, last civilian
  employer, or direct move from Miami to OSS is claimed.
- **Jacques Lucien LeBaigue** served in the **U.S. Army Coast Artillery
  Corps** after his May 1943 commission and before OSS recruited him in
  September 1943, according to the [archival study citing Box 439](https://www.academia.edu/33477933/El_enigma_del_mito_y_la_historia_Basque_code_talkers_en_la_Segunda_Guerra_Mundial_La_OSS_y_el_Servicio_Vasco_de_Informaci%C3%B3n_la_Organizaci%C3%B3n_Airedale).
  [General Orders no. 87](https://valor.militarytimes.com/hero/22373/)
  independently corroborates the branch. This is an immediate military
  predecessor, not a named civilian employer.
- Exactly matched Army entries identify **Willard E. Lay** in the architect
  category and **Henry L. Layton** as a carpenter, before OSS formation. Five
  later entries support qualified occupation categories, not companies.
  The exact auxiliary record for **Hazel P. Leab** dates her auxiliary
  entry and records a civilian secretarial category, both qualified. It
  does not establish a paymaster, job dates or the date she joined OSS.
- **John G. Lawton** and **Oscar J. Lax** remain separate: the shared
  protected field must not transfer the Army entry to either profile
  without independent corroboration. The two substantively conflicting
  **Julius Leblanc** candidates are individually retained and rejected as
  matches. A leading-zero lead for **Albert Lebail** was not accepted.
- The 1923 college register and the dealer's description of wartime letters
  are separate leads for **Nannie B. Layfield**. The latter was not an
  inspection of the original letters; the printed auxiliary field did
  not match. A 1943 finding aid catalogs **V. J. Lazovich** correspondence
  but does not identify a paymaster. Neither lead is a published claim.

Page dispositions: **2 completed** (one from earlier research), **1
documented earlier employer**, **8 occupations**, **2 conflicts**, **28
identity referrals**, and **5 archival referrals**. No physical personnel
file was reviewed in this batch.

## Coverage

| Measure | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,055 (96.3314%) |
| Profiles with a verified named employer | 723 (3.0209%) |
| Profiles with a verified affiliation | 1,750 (7.3121%) |
| Profiles assessed for archival follow-up | 21,818 (91.1628%) |
| Profiles not yet attempted | 878 |
| Profiles with archival-review disposition | 11,774 |
| Citations / unique source documents | 11,818 / 7,150 |

Whole-database claims: **2,106 confirmed**, **6,793 high**, **4,459
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity and foreign-key checks, all **737** Python tests, and
the **200-profile** structural audit passed. The audit does not infer
gender from names. All **46** printed names were checked visually using
an index crop that omitted protected fields.

The production build produced **25,851 pages** and checked **23,933**
static profiles. All **78 browser checks**, including **30 axe checks**,
passed. All internal links resolve; **54,287** distinct external URLs
were inventoried, not all fetched. The independent privacy scan found
zero unexpected full identifiers across **25,923** public artifacts.

## Resume

Use private `research/backups/batch1179-page269-final.sqlite`. To replay on
a copy of the [earlier checkpoint](research_batch_1179_page269_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page269-army_batch-1179_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1179_page269_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page269-closeout_batch-1179_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1179_page269_closeout.csv
```

Continue with page 270. Recorded attempts are not equivalent to a resolved
identity, a verified employer, or a completed physical review.
