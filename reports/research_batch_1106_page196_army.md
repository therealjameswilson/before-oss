# Batch 1106 — Army, auxiliary corps, and named affiliations

This working checkpoint records a first research disposition for 25
people: 21 on index page 196 and four earlier or later in the index
found by the auxiliary-corps comparison. It is not yet deployed.
With the four opening reviews, 25 of page 196's 46 filings have a
first disposition. All remain separate and the source transcription
and normalization are unchanged.

## What the records establish

- **Edward Yarnall Hartshorne Jr. (indexed E Y Hartshorne):** The
  [April 1936 university appointment announcement](https://www.thecrimson.com/article/1936/4/17/six-men-appointed-to-positions-in/)
  names Harvard as his employer for a sociology appointment starting
  September 1. [Christian Meyer's study, pp. 35 and 55](https://open.ifz-muenchen.de/server/api/core/bitstreams/154e66bf-57da-4bf2-8648-7813757a7d2e/content)
  also places him with the Coordinator of Information by September 1941.
  [The NARA administrative history](https://www.archives.gov/research/guide-fed-records/groups/226.html)
  dates OSS to June 1942; its institutional succession does not prove
  his individual transfer order or the final Harvard employment date.
- **Sidney L. Harrow:** The [National Park Service account and note 164](https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm)
  corroborate the official Army entry and distinguish Philadelphia trial
  practice from the Army draft that preceded OSS recruitment. No firm
  or self-employment arrangement is established.
- **Joel T. Hartmeister:** The [April 1943 war diary](https://57thbombwing.com/321stHistory/321_BG_1943-04.pdf),
  [aircrew report index](https://www.armyaircorpsmuseum.org/missing-aircrew-reports/macr-01307-42-64590.cfm),
  and [Kyriakos Nalmpantis's archival study, p. 212 and n. 343](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=kent1271704826&disposition=inline)
  distinguish Army Air Forces service from later OSS recruitment
  in Greece. No civilian employer was identified. He is not Joel L. Hart.
- **Reginald Frederick Lakin Harrison:** The [1946 Gazette](https://www.thegazette.co.uk/London/issue/37617/supplement/3121/data.pdf)
  and [1948 Gazette](https://www.thegazette.co.uk/London/issue/38288/supplement/2919/data.pdf)
  independently identify the British officer, consistent with the index
  note. An [unofficial service chronology](https://www.unithistories.com/officers/Army_officers_H01.html)
  dates an earlier commission and identifies two distinct shipping
  companies. These three affiliation claims are qualified, and neither
  company is counted as a verified employer. The Gazette also mentions
  J. & C. Harrison in a different person's entry; it is not evidence of
  employment there for Reginald.
- The Army's [occupation codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  gives **aircraft building**, not automobile manufacturing, for the
  `5-03` and `9-03` codes in Kenneth G. Hart's and Joel L. Hart's
  entries. The printed table and the alphabetical index were both checked.
  Seven Army-entry civilian interpretations remain qualified as to OSS
  sequence. None names an employer.
- The [Army bulk file](https://catalog.archives.gov/id/1263923) has dated
  auxiliary entries for Minnie Alice Harrison, Ruth P. Hartleben, Ellen
  H. Fossom, Caroline Heller, and Alice L. James. They do not date OSS
  recruitment. The [OSS Labor Division report, pp. 295 and 299](https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf)
  independently identifies Heller's later WAC secretarial assignment
  in Paris. James's student code does not identify a school. Hawkins's
  plausible auxiliary match is withheld because another index filing
  shares the six-digit field.

## Linkage and privacy

The official 522-page index was re-downloaded, matched its frozen
manifest hash, and its page 196 name and grade columns were inspected.
The official Army file matched its 837,221,112-byte manifest and SHA-256.
Among 16 scoped eight-digit requests there were eight name agreements,
three name conflicts, and five nonhits. Perry/Parry is retained as a
lead, not a corrected name; the two substantively different names were
rejected. A nonhit is not evidence of nonservice.

The separate opt-in auxiliary comparison was grounded in the Army's
[official WAAC history, p. 46 n. 2](https://history.army.mil/portals/143/Images/Publications/catalog/11-8.pdf)
and the auxiliary grade and branch fields observed in the archived
file. This check restored only the observed prefix in memory, required
the name and initials to agree, and kept shared fields flagged. The
project-wide scan checked 1,661 distinct six-digit variants and saved
22 private auxiliary candidates. Six of those now have a saved manual
disposition (five accepted as historical identity links; one held).
The other 16 remain unreviewed candidates. One additional exact numeric
candidate was also checkpointed. No adapter match by itself promoted
an identity, changed a research status, or created an employer claim.
Raw comparison records and full identifiers are excluded from this
checkpoint's checked-in data and from public assets. No authenticated Catalog call
was made.

## Working totals and verification

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Index linked | 23,978 / 23,978 | 100.0000% |
| People with a saved research attempt | 19,968 / 23,934 | 83.4294% |
| Verified named-employer evidence | 618 / 23,934 | 2.5821% |
| Verified affiliation evidence | 1,399 / 23,934 | 5.8452% |
| Assessed for archival follow-up (not files inspected) | 18,762 / 23,934 | 78.3906% |

There are 35,353 saved attempts, 3,966 first reviews still owed, 714
possible duplicate groups, 617 conflict signals, 9,437 source
registrations, and 5,451 distinct documents. Across all claims:
2,075 confirmed, 5,997 high, 3,940 medium, 406 low, 504 conflicting,
and five unresolved. The 25 new dispositions are 12 occupation or
student-only, eight archival review, four identity review, and one
documented earlier employer. Page 196 has 21 unstarted, ten
occupation-only, eight archival-review, six identity-review and one
documented earlier employer.

SQLite passed its integrity and foreign-key checks. The evidence and
decision import replayed without duplicates, immutable source rows
were unchanged, and no published or visibly qualified claim lacked a
citation. All 451 Python tests passed. A fresh site build and Pages
deployment have not been run for this checkpoint; Batch 1105 remains
the live release.

The working status totals are: 513 verified-employer, 343 documented
earlier named employer, 2,816 occupation-only, 333 completed,
1,156 no reliable result after the protocol, 10,984 requiring archival
review, 1,595 needing identity review, 99 needing chronology review,
538 conflicting sources, two blocked by source access, 331 candidate
found, 1,258 in progress, and 3,966 not started. These statuses are not
interchangeable with the population of 618 people with verified named
employer evidence. A separate replay from the opening checkpoint in
rebuild order agreed on SQLite counts and status totals.

Resume from the protected `research/backups/batch1106-page196-army.sqlite`
in the active checkout; continue with the 21 page 196 records still
marked `not_started`. The [README](../README.md) documents the private
auxiliary matching command. The reviewed evidence bundle SHA-256 is
`46af3710aee089cd2e319a8a895e0c4a54b76170109cc220b264b6d051713785`.
