# Batch 1168: page 258 closeout

All **46** rows on [printed page 258](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=258)
have a saved source review or an existing reviewed identity. The row-level
alphabetical review preserves two source rows for David Krech and his
documented earlier name Isadore Krechevsky. The page represents **45** distinct
profiles; **44** first reviews and **24** claims were added across the batch.

## Sources and limits

- **Richard Krautheimer:** [Vassar](https://vcencyclopedia.vassar.edu/faculty/prominent-faculty/richard-krautheimer/)
  and the [German biographical authority](https://www.deutsche-biographie.de/gnd120309521.html?language=de)
  document teaching before wartime service, but describe OSS dates differently.
  Vassar and the University of Louisville are distinct employers. The Marburg
  role does not provide independent evidence of pay or an appointment contract.
- **Richard Frederick Kranstover:** his [obituary](https://www.legacy.com/funeral-homes/obituaries/name/name-name-obituary?pid=180220524&v=batesville&view=guestbook)
  distinguishes Whitefish Bay High School from subsequent Army entry and OSS
  selection. An [ADST interview](https://adst.org/OH%20TOCs/Kranstover.Peter.pdf#page=8)
  corroborates the sequence, but the precise Army unit and transfer date are
  undetermined. Neither schooling nor Army service is a named civilian employer.
- **Benjamin A. Krasniansky:** a [1944 issue of The Sentinel](https://www.idaillinois.org/digital/api/collection/p16614coll14/id/50315/download)
  names two universities attended. They remain qualified because the identity
  and dates relative to OSS are not established; they are not employers.
- **Archival referrals:** a British SOE finding-aid lead for Gustave Kravtzoff
  does not show an earlier appointment; the Hanna P. Krebs school finding aid
  and a related wartime report are leads, not school or employer claims. A
  zero-padded Army comparison for Steve Kranik is a lead, not an exact match.
  Paul L. Kraus and Paul L. Krauss remain separate. Printed spellings have been
  visually checked, including Gusteve Krause and Bertrsm Kreis.

## Coverage at this checkpoint

| Measure | Count |
| --- | ---: |
| Printed rows retained and linked | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a documented attempt | 22,604 (94.4470%) |
| Profiles with a verified named employer | 710 (2.9666%) |
| Profiles with a verified affiliation, including non-employment | 1,692 (7.0697%) |
| Profiles assessed for archival follow-up | 21,368 (89.2826%) |
| Profiles awaiting a first review | 1,329 |
| Profiles flagged as requiring archival review (research status) | 11,686 |
| Claim citations / unique source documents | 11,447 / 6,856 |

The database records **2,102** confirmed, **6,693** high, **4,345** medium,
**535** low, **512** conflicting and **5** unresolved claims. The
[coverage report](research_coverage.md) gives the full status and confidence
distribution. Research attempts and archival assessments are not findings or
claims that an original folder has been inspected.

## Resume

Start with `research/backups/batch1168-page258-closed.sqlite` in the private
active research workspace, or import the page 258 closeout after the
[Army checkpoint](research_batch_1168_page258_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page258-closeout_batch-1168_2026-11-30.json
```

The next printed-index cohort is page 259. Unresolved page 258 cases remain
eligible for targeted research, especially signed personnel and orders files.
