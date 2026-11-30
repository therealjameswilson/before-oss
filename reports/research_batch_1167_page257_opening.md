# Batch 1167: page 257 working checkpoint

Three profiles have first source reviews on
[printed page 257](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=257).
A fourth outcome cross-references a separate earlier filing. The working
copy adds five cited affiliations, no verified named employer, and keeps
the research separate from the currently published page 256 release.

- **Frances Schachter Kornbluth** graduated from **Brooklyn College**
  in 1940. The [college alumni record, image 22](https://www.brooklyn.edu/wp-content/uploads/MAG-4.1.pdf#page=22)
  supports the affiliation. Her [obituary](https://www.legacy.com/us/obituaries/nytimes/name/frances-kornbluth-obituary?id=52145038)
  confirms the music degree and wartime OSS employment. It does not
  identify a civilian job between graduation and OSS.
- **Miloš Kosec** studied physical education in Belgrade, per the
  [Slovenian Sports Museum](https://muzejsporta.si/2025/10/01/milos-kosec/).
  [Blaž Torkar's archival research, image 5](https://zdjp.si/wp-content/uploads/2015/09/torkar1.pdf#page=5)
  puts his 1st Overseas Brigade service in Italy before being sent to
  OSS training. Torkar’s [dissertation, image 113](https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=113)
  explicitly equates him with **Melvin Coster**. Printed page 94, Box 147,
  and page 257, Box 417, remain separate and cross-referenced. Claims are
  attached only to Kosec to avoid double-counting while comparison of
  signed folders is pending.
- **Huey Louis Kostanick** graduated from the **University of
  Pittsburgh** in 1940, then completed a master’s at **Clark University**
  in 1942. The [University of California memorial](https://senate.universityofcalifornia.edu/_files/inmemoriam/html/HueyLouisKostanick.htm)
  places the first civilian OSS work in 1942–43 and the Army assignment
  before a *return* to OSS. It does not give months for the 1942 degree
  or the first OSS appointment. Neither school is an employer.

The private checkpoint has **22,517 / 23,933 (94.0835%)** profiles with
documented research attempts, **707** verified named employers,
**1,675** verified affiliations and **21,285** assessed for archival
follow-up. **1,416** await a first attempt. It records **11,390**
citations across **6,814** unique source documents.

## Resume

The private backup is `research/backups/batch1167-page257-kosec.sqlite`
in the active local research workspace. To replay, import
`research/evidence-page257-opening_batch-1167_2026-11-30.json` into a
copy of the page 256 closed checkpoint with
`python3 -m oss_research --db CHECKPOINT import-reviewed-evidence BUNDLE`.
Then continue the pinned page 257 exact-field review:

```sh
python3 -m scripts.compare_reviewed_army_fields --database CHECKPOINT --file PINNED_ARMY_ZIP --page 257 --include-short
python3 -m scripts.census_reviewed_army_names --database CHECKPOINT --archive PINNED_ARMY_ZIP --page 257
```

The comparisons already scanned **9,200,232** Army records: **29**
bounded field comparisons returned **23** exact hits; the literal-name
census covers the entire **46**-row page. The short-field leads, both
Lawrence Korpita dossiers, and the Dennis Countouris/Kountouris shared
field require separate adjudication. Review Rudolf J. Kostelecky’s own
paragraph in the Hoover survey, not the adjacent Douglas Aircraft
accountant paragraph. Keep Kostanick’s Army evidence separate from his
first civilian OSS date. A digitized 1940s employment-board memorandum
is a working lead for Kazue Kozeni, pending identity and appointment
chronology.
