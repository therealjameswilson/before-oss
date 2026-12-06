# Batch 1456: Box 720 documentary review

Reviewed all **25** filings in [printed p. 432, rows
20–44](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=432).
Visual review preserved `Wiliam`, `S/Sgt`, `two midd`
and `Belgian`. No original field or filing membership changed.

## Findings

- **Jane C Smiley:** Her [Library of Congress biographical
  sheet](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004har13/2004har13.pdf#page=94)
  gives Jane Constance Smiley. An [independent firsthand
  interview](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004har14/2004har14.pdf#page=9)
  specifically names Jane C. Smiley in OSS at Cairo.
  The [oral-history summary](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004har13/2004har13.pdf#page=1)
  gives a year teaching English at an unnamed public school
  in Alfred; the [ANERA biography](https://www.anera.org/wp-content/uploads/2013/03/24_July-to-October-1973.pdf#page=2)
  places teaching before OSS. The dates and legal name
  of the employer, and the last civilian role or immediate
  predecessor, are not established. Cornell is an
  [educational affiliation](https://cornellalumnimagazine.com/images/stories/cam_issues/2013_janfeb/Jf13_Obits.pdf#page=2),
  not a payroll employer. Cornell's [2012 class notice](https://ecommons.cornell.edu/bitstream/handle/1813/41350/2012_NovemberDecember.pdf#page=60)
  places her State Department work and SAIS study after the war.
  Batch 885's claim on the uninitialed **Jane Smiley** profile
  was withdrawn from the public facts but retained in the
  private evidence history. Both source rows and person IDs
  remain; a possible-duplicate group records that the jackets
  have not been compared.
- **Thomas T Smillie Jr.:** The [War Department casualty
  roll](https://nara-media-001.s3.amazonaws.com/arcmedia/media/images/28/31/28-3059a.gif)
  and [Army entry record](https://catalog.archives.gov/id/1263923)
  match the nonshared protected field in the OSS index.
  A [unit roster](https://trailblazersww2.org/rosters/C_274.pdf#page=6)
  identifies Company C, 274th Infantry Regiment. Its timing
  relative to OSS is unknown. The reported groundskeeping
  category does not identify a specific workplace.
- **Joe R Small and Wiliam C Smiley:** Two reserve cards date
  reserve entry, not active duty or OSS transfer. The Small
  card does not name a school. The Smiley card spells his
  given name William; the index's Wiliam is preserved.
  Five other verified comparisons date Army intake. None of
  the seven civilian classifications establishes a named
  employer or the timing of a job relative to OSS.
- **Jan Smets:** The [compiled 1945 chronology](https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf#page=219)
  remains a probable service-identity lead. An initial OSS
  connection and earlier employment are not established.

Of **9** nonshared exact comparisons, **6** agreed on the
name, **1** had a documented spelling variation, and **2**
missed. The separate padded comparison missed. **9** rows
had bounded literal-name hits and one common-name search
saturated. Literal hits alone created no new identity matches.

## Database audit and replay

Added **25** documented attempts, **10** affiliations,
**11** claims (**1** confirmed, **9** high, **1** medium),
**17** citations and **11** distinct source documents.
Box 720 has **10** primary archival reviews, **7** identity
reviews, **1** temporal review and **7** occupation findings.
The 200-profile audit, SQLite integrity and foreign keys passed.
Replay from Batch 1455 reproduced the material values in all
nine audited tables; a second import did not duplicate records.

The database now holds **45,583** attempts, **17,411**
citations and **9,951** distinct source documents; all **23,978**
index rows are linked. All **23,930** active profiles have
a logged attempt, source inspection and archival assessment.
**827** people (**3.4559%**) have a verified named employer;
**2,258** (**9.4359%**) have a verified affiliation. **10,943**
remain in the primary archival-review queue. These counts
do not imply that every career has been reconstructed.

## Staged website

The production build has **26,325** routes plus 404. It
adds source-register page 88 and removes no routes.
All **23,930** profiles match the **26** public shards;
all **11** legacy profile URLs resolve. Internal links passed.
**56,027** external URLs were inventoried, not all requested.
Type checks, **1,654** Python tests and **90** browser checks
passed, including **30** accessibility checks across phone,
tablet and desktop. All **67**
manifest assets match (**209,188,090** bytes), and the
independent privacy audit found **0** unexpected identifiers
among **26,398** public artifacts. Staged manifest SHA-256:
`fa2cbc6d8b869e70096e34ad456ce160284571af15a5b8e9d4831771da2c4ba2`.

Replay on a private copy of Batch 1455:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box720-closeout_batch-1456_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

The generator checks the official Army archive hash and, for
the image-only casualty check, takes a local cropped PNG of
the Smillie entry in the cited War Department image (crop
`left=149, top=753, width=285, height=13` pixels at the original
resolution, then upscale to width 1650). It emits neither OCR
text nor the protected field. The public site remains at
[Batch 1452](release_batch_1452.md); this batch is staged.

Next: [Box 721](../research/box721-opening_2026-12-06.md),
**33** filings.
