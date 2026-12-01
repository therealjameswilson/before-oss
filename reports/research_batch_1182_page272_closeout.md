# Batch 1182: page 272 closeout

All **46** entries on [printed page 272](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=272)
received a first evidence review. The batch adds **21 cited claims**
(**6 high**, **15 medium**), including the four in the
[Lemberger opening checkpoint](research_batch_1182_page272_opening.md).
No new claim establishes a verified named civilian employer or an immediate
prior assignment.

- An [Italian military award](https://www.gazzettaufficiale.it/eli/gu/1956/01/24/19/sg/pdf#page=4)
  places **Dario Lelli** in naval service in Sardinia before the July 1944
  Veneto mission. [Corriere delle Alpi](https://www.corrierealpi.it/cronaca/sulle-tracce-della-missione-tacoma-dn9tu5lg)
  names him with the OSS mission in the same role and region. This is
  earlier military service, not a dated transfer or civilian job.
- The [Ordre de la Libération](https://www.ordredelaliberation.fr/fr/compagnons/paul-leistenschneider)
  documents **Paul Leistenschneider’s** legal occupation, infantry service,
  wartime Kléber network role, and later entry into the Free French Forces.
  The original Allied entry prints **Paul Leisten-Schnei**; the French
  rank corroborates the match. No law office or OSS hire is identified.
- **Twelve** Army entries have cited occupation or student categories.
  **Lloyd H. Leknas’s** category includes drillers in mineral extraction
  or construction and does **not** establish oil-industry work. The
  dated card for **Roland F. Lemay** does not apply to **Roland F. Lenay**.
- Two incompatible literal names and two common-name returns were
  held without roles. The late, padded-field **Milton Lemacks** comparison
  leads to a 1946 Army card, not evidence of wartime employment.
  **Louis E. Leipold** and **Louis Leopold** remain separate.

Page outcomes: **14 occupation only**, **19 identity referrals**,
**11 archival referrals**, and **2 conflicts**. The original 46 printed
names were checked in a crop without protected identifiers. No physical
personnel file was inspected.

| Measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,147 (96.7158%) |
| Profiles with a verified named employer | 725 (3.0293%) |
| Profiles with a verified affiliation | 1,756 (7.3371%) |
| Profiles assessed for archival follow-up | 21,945 (91.6935%) |
| Profiles not yet attempted | 786 |
| Profiles still in progress | 1,026 |
| Profiles with archival-review disposition | 11,799 |
| Citations / distinct evidence documents | 11,874 / 7,187 |

Whole-database claims: **2,107 confirmed**, **6,805 high**, **4,490
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
SQLite integrity, foreign-key checks, and the 200-profile structural
audit passed. A recorded attempt, a verified affiliation and a verified
employer measure different things; archival assessment is not file access.

All **755 Python tests** and **78 browser checks**, including **30 axe
checks**, passed. The build verified **23,933** direct person routes and
all internal links across **25,859** HTML pages. The link checker
inventoried **54,313** external URLs; it did not fetch them all. The
identifier audit found zero unexpected full protected identifiers
across **25,931** built artifacts. All **67** manifest assets matched locally.

## Resume

Use private `research/backups/batch1182-page272-final.sqlite`. To replay
on a copy of the [opening checkpoint](research_batch_1182_page272_opening.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page272-army_batch-1182_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1182_page272_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page272-closeout_batch-1182_2026-11-30.json
```

Continue page 273. Keep possible duplicates separate unless corroborated.
