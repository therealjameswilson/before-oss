# Batch 1183: page 273 closeout

All **46** entries on [printed page 273](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=273)
received individual first evidence reviews, and one received a follow-up.
The batch adds **12 cited claims** (**8 high**, **4 medium**), including the
[opening checkpoint](research_batch_1183_page273_opening.md). No physical
personnel file was inspected.

- **Wassily W. Leontief:** the [Harvard faculty minute](https://news.harvard.edu/gazette/story/2002/11/faculty-of-arts-and-sciences-memorial-minute-3/),
  [NBER annual report](https://www.nber.org/system/files/chapters/c4295/c4295.pdf#page=14)
  and [BLS history](https://www.bls.gov/opub/mlr/2001/06/art3full.pdf#page=3)
  document distinct appointments. The Harvard and federal roles may
  have overlapped; he was on leave from Harvard when he joined OSS.
  The sources do not establish a sole last employer or a Bureau-to-OSS transfer. The earlier Kiel
  research and railway ministry assignment are cited separately.
- **Maurice Albert Lepage:** the [Libre Résistance archival biography](https://www.libreresistance.com/wp-content/uploads/2019/03/Bulletin-N%C2%B041-V8b-BD.pdf#page=24)
  identifies only the officer dossier through the corroborated name,
  grade, and protected commission field. It documents earlier cooking
  for the Compagnie Générale Transatlantique and identifies his final
  U.S. Army posting, 398th Infantry headquarters, before a May 24, 1943,
  OSS transfer. Neither the ship nor the regiment is used to invent a
  last civilian employer. The other printed Lepage remains unresolved.
- **Yausing Leong:** historical work by **Yau Sing Leong** is a qualified
  identity lead, not a verified match. The [scholarly study](https://doi.org/10.1017/S1053837224000245)
  documents Columbia and Brookings work for the candidate. The [1940
  federal catalog](https://www.govinfo.gov/content/pkg/GOVPUB-GP3-0e3baa1f9d46653f07f84f51ded32ee6/pdf/GOVPUB-GP3-0e3baa1f9d46653f07f84f51ded32ee6.pdf#page=107)
  establishes a copper-mining report byline, not payroll or oil employment.
- **Rudolph H. Lentz’s** Army category concerns post-office clerical work,
  with no particular employer verified. **William Leonardos’s** wartime
  roster and memorial corroborate his service, not his earlier work.
  **Armand A. Leresche** has a dated correspondence lead at NYPL; an
  author credit and correspondence alone do not establish employment.

Page outcomes: **2** documented earlier employer, **1** occupation only,
**35** identity referrals, and **8** archival referrals. The original
46 printed names were visually checked in a crop without protected
identifiers. Four pairs of separately printed exact names remain
distinct, as do the **Louis E. Leipold / Louis Leopold** dossiers on
pages 272 and 273.

| Measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,193 (96.9080%) |
| Profiles with a verified named employer | 727 (3.0376%) |
| Profiles with a verified affiliation | 1,758 (7.3455%) |
| Profiles assessed for archival follow-up | 21,982 (91.8481%) |
| Profiles not yet attempted | 740 |
| Profiles still in progress | 1,026 |
| Profiles with archival-review disposition | 11,807 |
| Citations / distinct evidence documents | 11,900 / 7,206 |

Whole-database claims: **2,107 confirmed**, **6,813 high**, **4,494
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The SQLite integrity and foreign-key checks and the **200-profile**
structural audit passed. Research-attempt coverage is not the share of
historical identities or employers that have been verified. Archival
assessment does not mean that a file has been accessed.

All **760 Python tests** and **78 browser checks**, including **30
axe checks**, passed. The production verifier matched **23,933** direct
person profiles. Internal links resolved across **25,864** HTML pages;
**54,330** distinct external URLs were inventoried, not all fetched. The
public-identifier audit found zero unexpected full protected identifiers
across **25,936** artifacts. All **67** manifest assets matched locally.

## Resume

Use the private backup `research/backups/batch1183-page273-final-revised.sqlite`.
On a copy of the [opening checkpoint](research_batch_1183_page273_opening.md),
replay the two remaining bundles:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page273-closeout_batch-1183_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page273-lepage_batch-1183_2026-12-01.json
```

Continue page 274. The separate Edmond Lesout dossiers require
an identity-specific match; do not transfer his colleague's work role.
