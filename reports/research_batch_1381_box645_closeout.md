# Batch 1381: Box 645 documentary review

Reviewed all **26** printed filings on p. **392**, rows **21–46**.
Visual comparison confirms row **21** is at **230/86/39/03** and rows
**22–46** are at **230/86/39/04**. The printed suffix and clipped
`photogra`, `Honorab`, `French`, `Record`, and `also AS` notes
were preserved without assigning meaning to incomplete text.

## Findings

- **Curt Riess.** [Pierre Lazareff’s first-person account, p. 358 n. 1](https://www.classiques.uqam.ca/contemporains/Lazareff_Pierre/Derniere_edition/Derniere_edition_IMAGE.pdf#page=189)
  names him as *Paris-soir* correspondent in Berlin and then New York.
  [The Heuss edition’s biographical register](https://www.theodor-heuss-haus.de/fileadmin/thh-webportal/004_forschung-bildung/stuttgarter-ausgabe/Theodor-Heuss-Stuttgarter-Ausgabe-Briefe_1959-63_Fotosunkenntlich.pdf#page=580)
  corroborates the U.S. correspondence. His [agency biography](https://ava-international.de/en/author/curt-riess)
  and the [Munzinger register](https://www.munzinger.de/register/portrait/biographien/wd/00/00000008286)
  document earlier Berlin sports journalism and editing at
  **12-Uhr-Blatt**. His [May 1940 *Esquire* byline, pp. 42–43](https://classic.esquire.com/issue/19400501)
  is a contribution, not a staff job. The [CIA retrospective, p. 48 ¶8](https://www.cia.gov/readingroom/docs/PAPER%20MILLS%20AND%20FABRICATION_0001.pdf#page=54)
  reports freelance writing and says his 1944 application was declined.
  Neither the index nor that decision settles whether he ever received
  a separate appointment. The freelance observation retains its stable
  key but no longer carries 1944 as an inferred end date.
- **André Rigot.** The [French military inventory, image 233](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=233)
  identifies **GR 28 P 4 169/26** and cross-refers **GR 16 P 511563**.
  [The local historical account, notes 1 and 3](https://www.tharva.fr/les-fusill%C3%A9s-de-nioche/notes-sources-et-bibliographie)
  reports a Constantine Zouave regiment appointment followed by a
  December 1943 transfer to the BCRA. These are qualified military
  observations, not employers or confirmed immediate transfers into
  OSS. The inventory identifies the jacket but is not its contents.
- **Ivan B. Rigby.** His April 1942 Army intake records a teachers
  and instructors category. The [American Folk Art Museum finding aid](https://folkartmuseum.libraryhost.com/resources/the_francis_y_duval_and_ivan_b_rigby_early_america)
  identifies Pratt teaching without dating it before the Army intake.
  No Pratt employment is published in the pre-OSS timeline.
- **Army observations.** Six distinct wartime cards support dates
  of intake or Reserve enrollment and carefully bounded civilian
  categories. The two **John E. Riley** rows have different protected
  identifiers and keep distinct person IDs. One card documents March
  1945 intake and a drivers category; the other documents December
  1942 Reserve enrollment and a student category. Reserve enrollment
  does not establish activation. **James L. Riley’s** 1946 card
  supplies identity context only, not a pre-OSS assignment. Two
  shortened-field checks did not yield matches.

## Checkpoint and verification

Added **26** reviewed attempts, **17** net public claims and
affiliations (**5** high, **12** medium), **4** organizations, and
**19** citation entries to **12** additional distinct documents. Box
outcomes: **18** archival-review, **7** temporal-review, **1**
verified-employer workflow profile. The named jobs are additional
evidence for an already verified profile, so the count of people with
verified employers did not rise.

All **23,978** printed rows remain linked to **23,932** active
profiles. Each profile has a logged attempt, source inspection and
archival assessment; **43,744** attempts are logged in total.
**811 / 23,932** have a verified named employer (**3.3888%**) and
**2,135 / 23,932** have a verified affiliation (**8.9211%**).
**11,907** profiles remain in archival-review status. There are
**15,703** citation records and **9,159** distinct documents. See
[coverage details](research_coverage.md) for all statuses and
confidence levels. First inspection is not completion of research.

SQLite integrity, foreign-key checks, and repeat import passed.
All extraction fields and person-to-row link keys remained unchanged;
only nine Box 645 identity rationale fields were updated on their
respective source records and links. The 200-profile structural audit
passed seven checks. Six staged profile comparisons verified chronology,
qualification and separation of the two Riley records. Python discovery
ran **1,344** tests, including one checkpoint-dependent fixture skipped
in discovery and passed separately against the private checkpoint.
The staged projection has **16,257** public claims. All **67** assets
(**196,256,642 bytes**) matched the manifest and there were no unexpected
full service identifiers across **69** scanned artifacts. Manifest SHA-256:
`e0bd36cdc7ce78370e3db05800ed51481292d8e35d183e0c7cce461d8ca8a5fb`.
Batch 1381 was staged, not deployed. The previous public website was
reachable and its verified-employer and affiliation counts remained
**807** and **2,108**.

Replay the [evidence bundle](../research/evidence-box645-closeout_batch-1381_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box645-closeout_batch-1381_2026-12-05.json
```

Resume with Box **646**, **19** filings on printed p. **393**, rows
**1–19**, location **230/86/39/04**.
