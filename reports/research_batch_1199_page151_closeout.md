# Batch 1199: page 151 first-review closeout

All **46** [printed originals](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=151)
remain distinct and have recorded outcomes. This batch adds **45** first
reviews and **18** cited claims (**6 high**, **12 qualified medium**).
It preserves the earlier James R. Forgan review. No physical personnel
file was examined; these are not 46 completed pre-histories.

- **Jean Forman** worked in the Paris leather-goods trade and later
  served as a French Navy electrician and in the Free French Forces.
  The [Musée de la Résistance biography and enlistment record](https://museedelaresistanceenligne.org/media10360-Jean-Forman)
  distinguish July 11, 1940 incorporation from the September 14
  signature. The evidence does not name a civilian employer or show
  his immediate OSS handoff.
- **George Forney’s** indexed grade is lieutenant and his explicit
  branch note is **USNR**. The reviewed profile uses the naval
  classification without assigning a previous Navy command.
- The [Army review](research_batch_1199_page151_army.md) recorded
  **11** occupation categories and held **7** exact-field candidates.
  Three candidates found only after padding supply no public claims.
  The uninitialed William Formeca roster and the separate W. G.
  Formeca entry do not settle the index’s **J.** The November 1945
  Robert H. Forsyth candidate comes after OSS dissolution.
- The [Formichelli checkpoint](research_batch_1199_page151_formichelli.md)
  distinguishes his Army path into OSS from earlier engineer
  training. The [Forsten checkpoint](research_batch_1199_page151_forsten.md)
  documents two qualified State Department appointments without
  claiming they immediately preceded OSS.
- USDA chief photographer Reuben Ford and the Formanek press-tour
  mention remain leads, not linked jobs. Theodore S. Fornowski's
  wartime roster gives no earlier employer.

Page outcomes: **25** need identity review, **9** require archival
review, **11** have occupation categories without an employer, and
**1** already had a documented earlier employer.

| Coverage measure | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,866 / 23,933 (99.7201%) |
| Verified named employer | 747 / 23,933 (3.1212%) |
| Verified affiliation | 1,822 / 23,933 (7.6129%) |
| Assessed for archival follow-up | 22,648 / 23,933 (94.6308%) |

Queue: **67** not started; **984** in progress; **282** candidate
found; **3,751** need identity review; **258** need temporal review;
**551** verified employer found; **436** documented earlier
employer; **3,513** occupation only; **647** conflicting sources;
**1,156** no reliable result after protocol; **2** blocked by source
access; **11,924** require archival review; **362** marked completed.
There are **717** possible duplicate groups and **730** conflict flags.

Claim grades: **2,113 confirmed**, **6,925 high**, **4,612 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. There are
**12,295** citations and **7,498** unique evidence documents.

## Release checks

SQLite integrity and foreign keys passed, as did **831** Python tests
and the seven checks in the stratified **200-profile** structural audit.
All **78** browser checks passed at desktop, phone and tablet widths,
including **30** accessibility checks.
The static build verified **23,933** direct profiles in **26** shards
plus **8** former routes. All internal links resolved across **25,904**
HTML files; **54,489** distinct external URLs were inventoried, not
all fetched. The public scan checked **25,976** artifacts and found no
unexpected full protected fields. The manifest matched **67** assets
(174,432,131 bytes), SHA-256
`c372c122aec052a32bcaa451b6f055c4aff44b5b8c7ff053e82e93bbea962b65`.

A disk-space failure affected the initial local build and tests. Two
verified, regenerable preview outputs were removed. The replacement
build and Python suite passed; the database and source files were
not removed.

## Resume

Use private `research/backups/batch1199-page151-final.sqlite`, or
replay this closeout on a copy of the
[Formichelli checkpoint](research_batch_1199_page151_formichelli.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page151-closeout_batch-1199_2026-12-01.json
python3 -m oss_research --db CHECKPOINT build-public-data
```

First reviews remain on pages **152 (44)** and **444 (23)**. After
first reviews, unresolved identity, timing, and archival cases
still require substantive follow-up.
The pinned Army comparison for page 152 yielded 12 exact-field
leads, two with name conflicts. A separate branch audit also flagged
six other originals with an explicit USNR note whose active person is
still categorized as Army; confirm each facsimile before changing the
person’s classification, especially where multiple rows are linked.
