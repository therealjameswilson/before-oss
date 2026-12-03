# Batch 1308 — Box 572

Reviewed December 3, 2026. Box 572 contains **28** printed entries:
22 on [page 349](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=349)
and six on [page 350](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=350),
all at **230/86/37/07**. The adjacent page 349 row 33 belongs to
Box 571. This review adds outcomes for **27** profiles, including
all **17** with a single log behind a negative disposition. Clinton
L. Olson’s already reviewed profile was left unchanged.

## Findings and limits

- **Iver C. Olsen** worked in Foreign Funds Control at the **U.S.
  Treasury Department** before OSS. The [Norwegian reference
  biography](https://snl.no/Iver_Olsen) dates the Treasury work from
  1940; [Susanne Berger’s study](https://www.raoul-wallenberg.eu/wp-content/uploads/2010/02/2001Sw_russ_asp.pdf#page=37)
  reports formal OSS entry in October 1943. A
  [1929 federal publications catalogue](https://www.govinfo.gov/content/pkg/GOVPUB-GP3-db3579669f4f12bd82f095c7e81bb602/pdf/GOVPUB-GP3-db3579669f4f12bd82f095c7e81bb602.pdf#page=23)
  separately names him as the compiler of Trade Information Bulletin
  659 for the Finance and Investment Division of the Bureau of Foreign
  and Domestic Commerce. The latter credit documents his work for the
  bureau, not the terms or dates of a paid appointment. The Treasury
  diary’s [March 1944 discussion](https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-716-635300/content/fulltext/morgenthau-diaries-1003)
  distinguishes his Treasury posting from his proposed War Refugee
  Board appointment. Neither the Stockholm posting nor the Board
  appointment is treated as his immediate predecessor to OSS. The
  precise transfer chronology remains open. The Dartmouth Navy
  namesake was not used as evidence.
- **Erling M. Olsen** and **Curtis Olson** are both individually
  linked to the selection roster in Matthew T. Bolland,
  [Among the Firsts](https://www.casematepublishers.com/9781636241227/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/),
  pp. 104–107, by name and nonshared protected reference. The **99th
  Infantry Battalion (Separate)** is their probable immediate
  military predecessor, not a civilian employer. The roster does not
  establish individual transfer dates. It lists Erling at a lower
  grade than the OSS index and does not license combining him with a
  later differently initialized mention.
- **Richard P. Ollenburg** and **Curtis Olson** have exact-match Army
  entry records dated January 24, 1942, and October 5, 1940,
  respectively. Both predate OSS; neither names the final preceding
  unit. **Erling M. Olsen** has a December 4, 1942 Army entry and
  **Rodney E. Olsen** has an October 21, 1942 reserve entry. These
  dates are not the dates of their first OSS assignments.
  [Army record collection](https://catalog.archives.gov/id/1263923).
- The Army records give broad civilian categories: accountants and
  auditors for Ollenburg, general farm hands for Curtis Olson,
  asbestos and insulation workers for Erling Olsen, and occupations
  in radio and phonograph manufacturing for Rodney Olsen. These do
  not name an employer or prove what the person did immediately
  before service. Ollenburg’s later teaching directory entry is not
  evidence of a prewar teaching role. Army codebook
  [image 170](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170),
  [image 172](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172)
  and [image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174).
- **Victor M. Oliveria** has a matched Army entry dated November 16,
  1945, after OSS closed; it adds no pre-OSS affiliation. **John E.
  Olsen** of Box 572 and **John E. Olson** of Box 573 share a
  protected reference. They remain separate filings. The name on
  the Army card does not by itself resolve the conflict or justify
  publishing an occupational claim.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Original printed rows linked | 23,978 / 23,978 |
| Active profiles with source inspection and archival assessment | 23,933 / 23,933 |
| Logged original personnel-file reviews | 8 |
| Profiles with verified employment or self-employment | 795 (3.3218%) |
| Profiles with a verified affiliation | 2,012 (8.4068%) |
| Profiles in the requires-archival-review status | 12,552 |
| Negative-protocol dispositions | 408 |
| Negative dispositions with one nonplanned log | 42 |
| Known commissioned in that one-log subset | 0 |
| Citation records / unique source documents | 14,038 / 8,503 |

A source inspection is not a completed pre-OSS history. Next in the
single-log recheck queue: **Box 573, page 350, row 10**. Full claim
and status distributions are in [research coverage](research_coverage.json).

Use a writable copy of the Batch 1307 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box572-recheck_batch-1308_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Two imports yielded one set of **27** attempt logs, **12** affiliations
and claims (four high, eight medium), **33** claim-source links,
**24** citation records for **10** newly represented documents,
and one new historical organization. SQLite integrity, foreign keys,
immutable source fields, source link membership, page QA, and the
check for 14 scoped protected identifiers passed. All seven checks
on the 200-profile audit and all **996** Python tests passed. Gender
was not inferred from names; a sourced gender stratum remains
unavailable for this audit. No new original OSS jacket was inspected
and no website deploy was made.
