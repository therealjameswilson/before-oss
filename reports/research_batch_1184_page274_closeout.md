# Batch 1184: page 274 closeout

All **46** profiles on [printed page 274](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=274)
have an individual outcome. The batch added **45 first reviews** and
**2 medium-confidence claims**. Jane Lester’s earlier evidence and
14 attempts were preserved unchanged. The
[Lesout checkpoint](research_batch_1184_page274_opening.md) is superseded.

- The [Libre Résistance biography](https://www.libreresistance.com/wp-content/uploads/2019/03/Bulletin-N%C2%B041-V8b-BD.pdf#page=24)
  describes **Edmond Lesout** working for the Compagnie Générale
  Transatlantique. It does not date that work or name his duties.
  The published cemetery transcription corroborates only the protected
  field in the second of two original filings. The first remains
  separate; neither is assigned a colleague’s occupation.
- A [French resistance register](https://www.cnd-castille.org/wp-content/uploads/2021/12/Livre_dOr_CND_CASTILLE-1.pdf#page=86)
  lists **Jacques Leroyer** in December 1941; the
  [French military inventory](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=51)
  lists his own dossier. These support a qualified institutional lead
  for the indexed **Jaques Leroyer**, not a confirmed identity, job or
  OSS transfer.
- **Marcus J. Leschin’s** [Princeton memorial](https://www.princeton.edu/~paw/archive_new/PAW07-08/13-0514/memorials.html)
  provides a plausible full name and class year, not independent
  wartime identification or earlier work. The
  [Athens report](https://www.elia.org.gr/userfiles/pdf_archieve/1946%202-146%20OSS%20Base%2C%20Athens%2C%20Emmanuel%2C%20%5B6%20pgs%5D%20226-210-WN13370-6%20%28Admin%29.pdf#page=2)
  mentions an ensign named **Levathes** in January 1946. No job or
  branch is transferred among the separate Constantine and Gus records.
- The 46 printed names were checked in a crop without protected
  identifiers. Neither of the two exact Army field comparisons nor the
  one short-field comparison returned a match. Compound given names
  outside the literal-name census are not described as negative hits.

Page outcomes: **34 identity referrals**, **10 archival referrals**,
**1 temporal referral**, and **1 previously documented occupation**.
No physical personnel file was inspected. The two claims do not add a
verified named employer or affiliation to the default analytics.

| Measure | Count |
| --- | ---: |
| Original rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded attempt | 23,238 (97.0961%) |
| Profiles with a verified named employer | 727 (3.0376%) |
| Profiles with a verified affiliation | 1,758 (7.3455%) |
| Profiles assessed for archival follow-up | 22,020 (92.0069%) |
| Profiles not yet attempted | 695 |
| Profiles still in progress | 1,026 |
| Profiles with archival-review disposition | 11,817 |
| Citations / distinct evidence documents | 11,911 / 7,214 |

Whole-database claims: **2,107 confirmed**, **6,813 high**, **4,496
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The SQLite integrity and foreign-key checks and 200-profile structural
audit passed. An attempt is not a verified identity or work history,
and an archival assessment does not mean the file was inspected.

All **763 Python tests** and **78 browser checks**, including **30 axe
checks**, passed. The build verified **23,933** direct person profiles.
Internal links resolved across **25,865** HTML pages. The link checker
inventoried **54,333** distinct external URLs, not all fetched. The
independent identifier audit found zero unexpected full protected
identifiers across **25,937** artifacts, and all **67** manifest assets
matched the local build.

## Resume

Use the private backup `research/backups/batch1184-page274-final.sqlite`,
or replay the closeout on a copy of the
[opening checkpoint database](research_batch_1184_page274_opening.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page274-closeout_batch-1184_2026-12-01.json
```

Continue page 275. Keep the George Levetine and George Levitine
filings separate until primary records corroborate a merge.
