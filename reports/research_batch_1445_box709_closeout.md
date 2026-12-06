# Batch 1445: Box 709 documentary review

Visually checked **21** filings at `230/86/40/06`:
[p. 426, row 33 and rows 35–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=426)
and [p. 427, rows 1–8](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=427).
The interleaved Box 711 filing remains outside this batch. No
source spelling, raw column or membership changed; seven existing
resolution annotations were updated.

## Documentary decisions

- **Peter M. F. Sichel:** His [first-person account of wine-cellar training](https://www.prweb.com/releases/cia_officer_turned_wine_personality_pens_the_secrets_of_his_life/prweb13310583.htm)
  and [Jancis Robinson's interview-based account](https://www.jancisrobinson.com/articles/new-yorks-mr-fixit)
  support the brief Bordeaux wine apprenticeship. It was earlier work,
  not his last documented civilian job. [Anderson's interview-based
  history](https://www.everand.com/book/769810071/The-Quiet-Americans-Four-CIA-Spies-at-the-Dawn-of-the-Cold-War-a-Tragedy-in-Three-Acts)
  and the [Telegraph obituary](https://www.yahoo.com/news/peter-sichel-refugee-nazis-made-162129368.html)
  describe work for an unnamed shoe wholesaler after he reached New York
  in 1941 and before he volunteered for the Army. A dated Army card
  records the stock-clerk group; it does not name the supplier. The
  obituary also reports intervening farm work in France, published as
  qualified occupational evidence with no named employer. A [CIA review](https://www.cia.gov/resources/csi/static/Intel-Officers-Bookshelf-60.4.pdf#page=19)
  of his memoir reports the Army Medical Corps assignment before OSS
  recruitment; the date he volunteered is not the exact posting date.
  The September 1942 intake card is retained separately. Do not transfer
  these affiliations to the adjacent shorter-name filing without original
  paperwork explaining the distinct identifying fields.
- **Richard C. Sickler:** The [original X-2 awards review, image 181](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=181)
  names a second lieutenant. [Pablo León Aguinaga's study,
  note 45](https://historiadelpresente.com/wp-content/uploads/2026/11/Pablo-Leon-Aguinaga-1.pdf#page=20)
  locates an August 1945 Record of Service with OSS in Box 709.
  [Jorge Marco's archival research](https://purehost.bath.ac.uk/ws/portalfiles/portal/164018080/Transnational_Soldiers.pdf#page=21)
  and [Carlos Piera's account](https://www.inclusion.gob.es/gl/web/cartaespana/w/ricardo-sicre-el-espia-practico)
  document the candidate Ricardo Sicre's earlier British Home Guard
  instruction. They do not connect that career to one of the two
  identically named rows. The lower filing alone matches an Army card;
  its civilian occupational group is not proof of a journalism employer
  or a link to the X-2 lieutenant. Inspect both jackets.
- **Rosemary Sidley:** A [July 1943 Associated Press report](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/a39c56eb-cc2e-43fb-92c3-426946e05a58/content#page=1)
  documents government stenography but does not name her agency. The
  [NARA request disposition log](https://www.governmentattic.org/5docs/ChmIssaNARA_2011.pdf#page=92)
  shows where to follow up, not what was in the released records.
  Publish the occupation with probable identity and uncertain timing,
  neither as a named employer nor as an immediate predecessor.
- **Other Army matches:** Nine exact comparisons returned seven name
  agreements, one name disagreement and one miss. Of five padded leads,
  one had an unaccepted candidate and four missed. Eleven bounded
  literal-name probes yielded one hit each, with none saturated.
  Only the five exact nonshared agreements contributed events.
  The shared card for James P Sicuranza and the Sideris/Sideropoulos
  cross-reference did not supply published events or occupations.
  Four civilian-category labels were published with no workplace
  asserted. Michael J Sicilian's January 1941 intake predates COI
  and OSS, not necessarily his first permanent duty assignment.
  **Post-release correction:** the manual's category 7-02, image
  174, is semiskilled automobile manufacturing. The first
  projection incorrectly labeled Bruce E Sibley's category as
  aircraft construction (a separate group). No employer or change
  to the date or status is implied. The corrected bundle keeps the
  same source, person, claim and attempt keys.

## Coverage and reproducibility

The import added **21** saved attempts, **12** affiliations,
**12** claims (**6** high, **6** medium), **29** citation records
and **15** distinct documents. Two affiliations and nine existing
claims were revised. Replay did not increase counts. SQLite
integrity and foreign keys and the automated 200-profile sample
passed. Box 709 dispositions: **9** identity, **5** primary archival,
**3** temporal, **2** conflict, **1** verified employer and
**1** occupation-only result.

The cumulative checkpoint has **45,315** saved attempts,
**17,133** citations, **9,839** distinct documents and
**11,115** profiles with primary archival-review status.
See the [coverage report](research_coverage.md) and
[release verification](release_batch_1445.md). Replay on a private
copy of the Batch 1444 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box709-closeout_batch-1445_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 710](../research/box710-opening_2026-12-06.md), **28** filings.
