# Batch 1311 — Box 575

Reviewed December 3, 2026. The box comprises **22** printed entries
on [page 351, rows 7–28](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=351),
at **230/86/38/01**. The source layout and both filing notes were
visually checked. The recheck covered all **10** previous negative
dispositions backed by a single nonplanned log.

## Findings and limits

- **Siegfried Oppenheim** worked as a stenographer at **Bellevue
  Hospital** and New York’s **Office of the Chief Medical Examiner**
  before Army service, according to the
  [Hoover Institution finding aid](https://oac.cdlib.org/findaid/ark:/13030/kt3489r70p).
  The two workplaces are separate. The finding aid does not say
  which came last. It documents a 1942 **Second Service Command**
  assignment and places him at **Camp Hood** in 1944–45. Camp Hood
  is the likely preceding military station, not a civilian
  employer or proof of an individual transfer date.
- **Felix E. Oppenheim** served in the **Belgian Army**, later
  studied at **Princeton**, and served in the **U.S. Army** before
  OSS. His [academic memorial](https://www.cambridge.org/core/journals/ps-political-science-and-politics/article/in-memoriam/D99C7943EB5A2B252D8DB9E97F5E1A64)
  names the OSS service and his [Frankfurt biography](https://www.stolpersteine-frankfurt.de/media/pages/aktuell/f4d8ac282a-1775818817/infoblatt_25-26_april_2026_caecilienchor_final1.pdf#page=20)
  corroborates his earlier service and schooling. His given name,
  birth year and protected reference support the link despite the
  garbled Army surname. The memorial reports a draft by June 1942;
  the card records a December 1942 entry. These may be different
  events. Neither the Army transcription nor the printed
  `ST. L` note was silently corrected, and the last U.S. Army unit
  was not inferred. Princeton is a student affiliation only.
- **James B. Opsata** was doing personnel work for the **Coordinator
  of Information by late August 1941**, earlier than the previously
  cited December evidence. The [CIA administrative history](https://goodtimesweb.org/covert-operations/2014/thomas-troy-donovan-and-the-cia-1981.pdf#page=95)
  establishes that earlier activity, not the exact appointment day.
  December letters [returning](https://documents2.theblackvault.com/documents-5/OSS/Bunche_Ralph.pdf#page=33)
  and [acknowledging](https://documents2.theblackvault.com/documents-5/OSS/Bunche_Ralph.pdf#page=32)
  National Youth Administration credentials supply a qualified
  earlier-agency lead. They do not establish employment terms or
  a direct transfer from that agency to COI. The confirmed
  institutional COI-to-OSS claim was updated in place.
- **Arthur Oppedisano** and **John Orban** match 1941 U.S. Army
  entry records that predate OSS. The Army category paired with
  Oppedisano covers laundry and related occupations; Orban’s
  covers otherwise unclassified furniture manufacture. Neither
  card identifies a firm or precise job. **Richard Opfar’s** card
  gives an advertising category, but his later Presentation Branch
  work does not name a civilian agency that employed him.
- The other matched Army cards distinguish reserve entry,
  broad occupational categories and student status from employers.
  **Edward Ordynowicz’s** 1943-year card has an invalid month.
  Its metal-products fabrication category is qualified and no
  entry day was published. **Donald W. Orahood’s** matched
  entry is from September 1946, after OSS closed, and adds no
  pre-OSS claim. [Army collection](https://catalog.archives.gov/id/1263923);
  occupational codebook [171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171),
  [173](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173),
  [174](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  and [304](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304).
- **Susan Oppenheim’s** note remains `aka Gjer`. **Ruth J.
  Oreckovsky’s** plausible full-name lead is not independently
  linked to the wartime grade; the postwar yearbook is not
  evidence of an earlier job.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with source inspection and archival assessment | 23,933 / 23,933 |
| Original personnel files logged as reviewed | 8 |
| Profiles with verified employment or self-employment | 796 (3.3260%) |
| Profiles with a verified affiliation | 2,017 (8.4277%) |
| Profiles in requires-archival-review status | 12,540 |
| Negative-protocol dispositions | 388 |
| Negative dispositions with one nonplanned log | 22 |
| Known commissioned in that single-log subset | 0 |
| Citation records / unique source documents | 14,102 / 8,533 |

The [coverage report](research_coverage.json) gives full claim
confidence and status distributions. Source inspections are not
completed histories. Next in the single-log recheck queue:
**Box 576, page 351, row 31**.

Use a writable copy of the Batch 1310 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box575-recheck_batch-1311_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Repeat imports produced one set of **22** new attempt logs,
**25** new claims and affiliations (eight high, seventeen medium),
and one in-place update to the existing confirmed Opsata claim
and affiliation. Net additions were **67** claim-source links,
**25** citation records for **14** newly represented documents,
and five organizations. No new original OSS personnel file was
reviewed and no website deployment was made.

SQLite integrity, foreign keys, unchanged original source fields,
person link membership, page QA and the in-place Opsata update
were verified. None of 17 scoped protected references appeared
in the checked files. All seven checks on the 200-profile audit
and all **1,009** Python tests passed. The audit did not infer gender
from the index.
