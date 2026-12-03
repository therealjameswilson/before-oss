# Batch 1312 — Box 576

Reviewed December 3, 2026. Box 576 contains **26** rows:
18 on [page 351](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=351)
and eight on [page 352](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=352),
all at **230/86/38/01**. This recheck includes the **five** previous
negative dispositions backed by one nonplanned research log.

## Findings and limits

- **Jacob Ornstein** was a paid graduate assistant in Spanish and
  Portuguese at the **University of Wisconsin** in the second
  semester of 1939–40. The [regents’ minutes](https://asset.library.wisc.edu/1711.dl/LCP2EVHQBTRO68Z/E/file-4bbed.pdf?dl=#page=27)
  document a salary adjustment, distinguishing employment from
  study. This is earlier than his already documented **Washington
  University** instructorship; it does not establish a new last
  employer before OSS.
- The [OSS board report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  records **Clifford H. O’Rourke’s** enlisted Army entry in
  October 1940 and his commission in July 1943 (PDF image 47,
  report p. 48, item XI). The earlier Army service is separate from
  the already documented Cairo replacement center immediately
  preceding his OSS assignment in January 1944.
- **Alekos X. Orkoulas** is named as a **122nd Infantry Battalion**
  member in the [individual memorial biography](https://www.uswarmemorials.org/html/people_details.php?PeopleID=24766).
  The [National Park Service history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  documents the recruiting pathway at unit level. The battalion is
  a probable, not precisely dated, individual predecessor. The
  indexed `also AS` note is unexpanded and the restaurant ownership
  mentioned later is not assigned to the pre-OSS period.
- Two **1930 Hungarian newspaper accounts** report a
  **László Ormos** contracted by Paramount as an assistant director.
  The [September 1](https://epa.oszk.hu/04400/04433/00565/pdf/EPA04433_hetfoi_naplo_1930_35.pdf#page=10)
  and [September 22](https://epa.oszk.hu/04400/04471/00047/pdf/EPA04471_reggeli_ujsag_02_evf_40_sz_1930_szeptember_22.pdf#page=16)
  issues document the film work, not the link to the unnumbered
  OSS filing. The claim is visibly qualified and excluded from
  verified employment counts.
- The [Blackland classbook](https://upload.wikimedia.org/wikipedia/commons/1/15/Blackland_Army_Air_Field_Texas_1943_Classbook.pdf#page=66)
  names **Corporal Theresa Orocchi** in the **748th WAC Post
  Headquarters Company**. That dated posting does not establish
  the immediate pre-OSS assignment or explain the shared
  protected reference with separately filed **Theresa A. Orroch**
  in Box 577. The two profiles remain separate. **Liberio / Liborio
  Orlando** and **John Orlowsci / Orlowski** also remain unresolved;
  no Army occupation is attributed across those discrepancies.
- **Joseph S. Orlowski** and **Louis Oros** match Army entry
  records dated September 19, 1941 and June 5, 1942 respectively.
  The former’s civilian category concerns structural or ornamental
  metalwork; the latter’s code **999** yields no publishable
  occupation. Entries for **Julien A. Orgeron**, **Jesse M. Orme**
  and **David K. Ormiston** add Army dates and broad civilian
  categories, not named employers or individual OSS transfer dates.
  [Army records](https://catalog.archives.gov/id/1263923);
  codebook [image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171),
  [image 172](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172)
  and [image 174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174).
- An exact match to the [federal accounting roll](https://www.dpaa.mil/portals/85/WWIIAccounting/wwii_una_NEW%20YORK_20210702.pdf#page=170)
  strengthens **Joseph J. Orlan’s** identity; it does not turn his
  documented amateur radio activity into employment.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with source inspection and archival assessment | 23,933 / 23,933 |
| Original personnel files logged as reviewed | 8 |
| Profiles with verified employment or self-employment | 796 (3.3260%) |
| Profiles with a verified affiliation | 2,019 (8.4361%) |
| Profiles in requires-archival-review status | 12,535 |
| Negative-protocol dispositions | 383 |
| Negative dispositions with one nonplanned log | 17 |
| Known commissioned in that single-log subset | 0 |
| Citation records / unique source documents | 14,135 / 8,548 |

Ornstein already counted as a person with a verified employer, so
the new Wisconsin evidence did not change the employment headcount.
See [research coverage](research_coverage.json) for the confidence
and status distributions. Source inspections are not completed
histories. Next in the single-log recheck queue: **Box 577, page 352,
row 10**.

Use a writable copy of the Batch 1311 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box576-recheck_batch-1312_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Repeat imports yielded one set of **26** new research logs, **14**
affiliations and claims (two confirmed, two high, ten medium), **36**
claim-source links, **33** citation records for **15** newly
represented documents, and one organization. No original OSS
personnel jacket was opened and the public site was not redeployed.

SQLite integrity and foreign keys passed. The original source fields,
person-link membership, and page QA were unchanged. None of 18 scoped
protected references appeared in the checked files. All seven checks
on the 200-profile audit and all **1,013** Python tests passed. The
audit did not infer gender from names.
