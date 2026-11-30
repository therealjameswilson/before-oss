# Batch 1147 — page 237 documentary checkpoint

This unreleased checkpoint saves **15 first reviews** and **one follow-up**,
without merging any profiles or altering the index. Page 237 has individual
outcomes for **19 of 46** profiles. The remaining **27** still require a
first review.

## What the records support

- **Joseph Michel Jourden:** The [naval memorial](https://memorial-national-des-marins.fr/j/6950-jourden-joseph-michel)
  places him in naval communications at Brest in 1940 and then assigned to
  the *Condorcet* at Toulon after returning to the French Navy in 1941.
  These are earlier military affiliations, not civilian jobs or proof of a
  direct OSS transfer. A [1949 French certificate](https://www.plan-sussex-1944.net/en/biographies/pdf/jourden_attestation_appartenance_FFC.pdf)
  recognizes a second-lieutenant equivalent for his joint wartime assignment.
  It does not establish a regular Navy commission.
- The [Fondation de la France Libre](https://francelibre.net/site/wp-content/uploads/2025/06/250625Brochure_LeConquet_Molene.pdf#page=61)
  reports an FNFL engagement on July 25, 1942; the memorial places the
  decision to join Free France after the November 1942 landings. The
  certificate uses July 25 for the date of
  [Decree 366](https://www.defense.gouv.fr/chemins-memoire/histoire-memoires/ressources-historiques/seconde-guerre-mondiale/resister/france-libre/decret-366),
  not the date Jourden signed. This may explain the discrepancy, but the
  FNFL claim stays qualified and undated. The
  [French finding aid](https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_J.pdf)
  identifies **GR 16 P 313032** for follow-up alongside NARA Box 384.
- Nine Army candidates were adjudicated using the previously verified
  exact-field comparisons, the original index labels, and the [wartime
  codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).
  Five support qualified observations: **Clair N. Jordan**, student;
  **Jackson R. Josling**, route work; **Almous G. Jourdan**, driver;
  **Manojlo K. Jovanovic**, manager or official not elsewhere classified;
  **Edward H. Judels**, accountant or auditor. The original codebook and
  amended student label were checked against PDF pages. The Army entries
  do not name organizations, establish a vehicle or specialty, or place
  those observations before each person's OSS intake.
- Four exact-field candidates remain probable, not public occupation
  assignments. Six other first reviews record individual archival leads or
  reasons for holding a match. In particular, the [prewar finance
  records](https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19090501.pdf)
  for Sherman B. Joost do not securely link their subject to the OSS major:
  the [Army history](https://arsof-history.org/articles/v4n1_myitkyina_part_1_page_1.html)
  uses variant names and cites a wartime document with a different middle
  initial. The broker's workplace remains a lead, not a profile claim.

The nine comparisons use the pinned Army extract and candidate checkpoint
already verified in the opening review. The underlying local flat file was
not readable for a new name-frequency scan. Common-name or incomplete-name
cases were held without an independent discriminator. No live Catalog API
calls were required for this checkpoint.

## Coverage from SQLite

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 | 100% |
| Active profiles with a saved research attempt | 21,717 / 23,933 | 90.7408% |
| Verified named employer | 671 / 23,933 | 2.8037% |
| Broader verified affiliation evidence | 1,564 / 23,933 | 6.5349% |
| Assessed for archival follow-up | 20,447 / 23,933 | 85.4343% |

**2,216** profiles have not started. There are **28,285** recorded attempt
rows excluding planned and budget-skipped entries; an attempt is not a
completed research protocol. The archive workflow currently marks
**11,469** profiles as `requires_archival_review`; an archival assessment
does not mean the original folder was requested or read.

The checkpoint added **eight** claims (two high, six medium) and **37**
claim-to-source links, without adding a verified named employer. Across
all claim types the active database has **2,099 confirmed**, **6,455 high**,
**4,082 medium**, **531 low**, **509 conflicting**, and **5 unresolved**
claims; these are not solely employment claims. It records **10,689**
citation records for **6,318** distinct documents, **716** possible
duplicate groups, and **647** conflicting profiles. Commissioned status is
yes on **2,546** profiles, no on **7,761**, and undetermined on **13,626**.

The original row/box/ID links and nine candidate IDs were verified before
import. Integrity and foreign-key checks, repeat import, the existing
Python suite (**600** checks), and **two** checkpoint regressions passed.
No production website build was run for this unpublished checkpoint.
The [live site](https://therealjameswilson.github.io/before-oss/) remains on
[Batch 1146](release_batch_1146.md) with **21,699** profiles attempted.

## Resume

Use the private `batch1147-page237-documentary.sqlite` backup, or replay
these into a copy of the [opening checkpoint](research_batch_1147_page237_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page237-documentary_batch-1147_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-jourden-navy_batch-1147_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1147_page237_documentary.csv
```

Continue case-level review of the 27 remaining page 237 profiles before
building the next release. No unsupported employment candidate was
promoted or marked as an exhausted search.
