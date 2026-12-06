# Batch 1433: Box 697 documentary review

Visually checked all **29** filings on the [NARA index, printed p. 420, rows 11–39](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=420), Edison C Serna through Victor E Sgarlata. All are at `230/86/40/04`. The index prints `FR. AIR` on the André Sérot line, `Ensign` on the Beurt SerVaas line and both initials `H L` for Richard Sexton.

## Documentary decisions

- **André Sérot.** The [Service historique de la Défense, dossier AI 1 P 31510 4](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-11/SHDAI_Dossiers-Carriere-militaires_Air_1856_1920_0.pdf#page=644) identifies the French aviation officer and final catalogued rank. The [infantry roster, GR 8 YE 63066](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_O-Z.pdf#page=289) identifies a distinct officer, André Laurent Frédéric Sérot. [Paul Paillole's biographical account](https://aassdn.org/amicale/biographie-colonel-andre-serot-2/) dates the relevant Sérot's infantry service to 1915, Saint-Cyr training to 1916, aviation to 1917 and the Algiers counterintelligence role to January 1943. These were French assignments, not civilian employment. The U.S. OSS relationship and its beginning still require the archived file.
- **Beurt R. SerVaas.** The [ATSU memorial](https://www.atsu.edu/news/in-memoriam-10-2) and [*Indianapolis Star* obituary](https://www.legacy.com/us/obituaries/indystar/name/beurt-servaas-obituary?id=19942310) place Shortridge teaching before OSS recruitment and identify the concurrent Purdue graduate study. The obituary reports an earlier janitorial job at Indiana University’s Indianapolis Extension Division and study in Mexico. The [IU alumni register, PDF image 3](https://institutionalmemory.iu.edu/aimrest/api/core/bitstreams/70c02f24-d8b2-4036-ab07-1ac50bba41f5/content#page=3) corroborates the 1941 degree, not payroll. The earlier Extension Division job remains a qualified employer claim. The DuPont scholarship and Purdue study are not evidence of DuPont or Purdue employment.
- **Felizia M. Seyd.** [Bremen passage transcription, AIII15-02.02.1937_N, sheet 3 entry 35](https://www.public-juling.de/passagierlisten/listen.php?ArchivIdent=AIII15-02.02.1937_N&ID=673088&abreisehafen=Bremen&ankunftshafen=New+York&lang=de&pass=Fischer) records the writer occupation before her documented 1938 and 1940 books. The [NYPL finding aid](https://archives.nypl.org/the/22650) independently recognizes the novelist. This does not verify the OSS middle initial or any publisher payroll. The later Dartmouth library position is not backdated.
- **Marjorie M. Severyns.** The [University of Washington biography](https://www.polisci.washington.edu/severyns-ravenholt-endowment) confirms the two earlier student affiliations and the OSS identity. Its mention of wartime Board of Economic Warfare work does not establish whether that assignment preceded OSS.
- **Elizabeth A. Seymour.** Retained the register, entry 497, and interview XXVI locator in the [Goodfellow papers](https://digitalcollections.hoover.org/objects/73269/board-of-officers-report). A wartime registry entry does not identify earlier employment. The linked collection requires consultation onsite; the full interview was not reviewed.
- **Peter Selz (Box 695 correction).** The Smithsonian’s 1937–38 date and [MoMA oral history](https://www.moma.org/momaorg/shared/pdfs/docs/learn/archives/transcript_selz.pdf) now support one public Columbia attendance entry. The duplicate remains in the private history as superseded, not as a discredited claim. No change to employer coverage.

The comparison returned **10** nonshared name agreements, **5** misses and **12** rows with literal leads, including three candidates for the nonmatching George A Seymour. The February 1946 Francis D. Severance card is identity context only. Do not extend the service ranges from intake or Reserve events, or convert seven documented occupational classifications into employers. The `992` and `999` fields remain unmapped. The `902` label was manually verified against [the compiled Army code lists, PDF image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174).

## Coverage and validation

The reviewed bundle adds **29** documented attempts, **24** new affiliations and claims (**15** high, **9** medium), and **24** citation records representing **8** additional distinct documents. It revises **3** affiliations and **6** claims. No printed source fields or source-row memberships changed. Thirteen source-row and person-link evidence annotations and one manual review flag were updated. Reimport leaves the counts stable; SQLite integrity, foreign keys and the automated 200-profile audit passed.

Box dispositions: **8** identity reviews, **4** temporal reviews, **8** occupation-only, **8** primary archival reviews and **1** already verified employer. At the checkpoint there are **23,978** linked rows, **23,930** active profiles, **45,027** attempts, **16,851** citations, **9,713** distinct documents and **11,287** primary archival-review cases. Index coverage, logged attempts, first inspection and archival assessment are all **100%**; this is not completed research for every profile. **822** profiles have a verified employer (**3.4350%**), and **2,236** have verified affiliations (**9.3439%**). [Status and confidence counts](research_coverage.md).

The staged Pages-compatible build contains **26,288** HTML files
(**26,287** indexed routes plus 404) and retains all previous routes.
The **23,930** direct profiles agree with the 26 shards; the 11 former
profile URLs redirect as expected. All internal links resolve; the
link checker inventoried **55,849** external URLs without fetching all
of them. All **67** manifest assets verify (**205,017,926** bytes).
The independent identifier audit found no unexpected matches across
**26,360** artifacts. Staged manifest SHA-256:

`f666b975d4d7eb2d7e713666ed9ebc381a75c4b8adbadb0715889f80f01e2b9f`.

All **1,549** Python tests and static type checks passed. Across
desktop, phone and tablet, **96** browser checks passed: **94** on the
full corrected run and the remaining **2** on an isolated phone retry
after timeouts. This includes **30** axe accessibility checks.
The previous
[Batch 1431 snapshot](release_batch_1431.md) remains live: its
manifest hash and the HTTP 200 [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were independently rechecked. This Box 697 snapshot is staged, not deployed.

## Replay

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box697-closeout_batch-1433_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 698](../research/box698-opening_2026-12-06.md), **21** filings.
