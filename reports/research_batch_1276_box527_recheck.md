# Batch 1276: Box 527 service and earlier-career review

The **19** negative dispositions with one nonplanned log in Box 527
received another source inspection. Seven need an original file, nine
need identity review, two now have Army-record civilian categories,
and one needs review of her wartime sequence. The batch added four
cited findings, but no verified pre-OSS employer.

## Anne Milliken: school and a separate civilian Navy lead

The [Yale graduate obituary record](https://www.cga.ct.gov/hco/books/Obituary_Record_of_Grads_Yale_1946-47.pdf#page=135)
identifies Anne Milliken under her later Franchetti name and dates her
attendance at **Bryn Mawr to 1937–38**. Brendan Connors's [University of Cagliari dissertation](https://iris.unica.it/retrieve/handle/11584/256018/318571/Tesi%20di%20dottorato-%20Brendan%20Connors.pdf#page=105)
identifies that Anne Milliken in OSS Rome, and the
[Maine Historical Society finding aid](https://mainehistoricalsociety.libraryhost.com/repositories/2/archival_objects/23808)
corroborates the later full name. The result is a student affiliation,
not employment or evidence of a degree.

Martin Joos [reproduces the 1942 Linguistic Society membership list](https://languagelog.ldc.upenn.edu/myl/JoosImprovisingReconverting.pdf#page=36)
in his history, printed p. 137, citing *Language* 18, pp. 306–307.
It places an Anne Milliken in **Navy Department civil service**.
The name and civilian context make this a strong lead for the indexed
person. The roster gives no title, termination date or OSS appointment.
The finding is qualified and excluded from verified-employer totals.
Request the Navy and OSS appointments before classing it as her last role.

The same Yale volume documents two Gerrish Hill Millikens, and the
[September 1941 defense bulletin](https://fraser.stlouisfed.org/files/docs/publications/oem/victory/victory_19410909.pdf#page=14)
lists a Gerrish Milliken with Deering, Milliken & Company but supplies
no suffix or OSS filing link. The elder's career is not assigned to
the index row or used as evidence of Anne's employment.

## Army entries: categories, not named employers

- **Spiro H. Millios:** The exact nonshared name-and-reference match
  is dated May 17, 1943. The [manual's sales-clerk category](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
  was visually verified. A [1959 restaurant reference](https://planning.dc.gov/sites/default/files/dc/sites/op/publication/attachments/Lunch%20Room%20and%20Shed%20Landmark%20Application%2007%2030%202015_0.pdf#page=22)
  does not name his wartime employer.
- **Hiram J. Mills:** The exact nonshared match is dated December 3,
  1942. The corrected [Army code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304),
  printed p. 284, labels his category student. It gives no school,
  course or degree.
- **Wayne A. Milligan:** A machine-only leading-zero comparison
  finds a same-name December 20, 1945 entry, after OSS dissolved.
  It is not an exact index match and supplies no pre-OSS claim.

The two wartime entries are qualified. Their dates do not establish
when the individuals joined OSS. The pinned comparison covered
**9,200,232** Army records: four exact eligible fields (two hits) and
three leading-zero-only comparisons (one hit).

## Pull packet and current coverage

RG 226, Entry A1-224, archival location **230/86/37/01**.
The name and rank columns were rendered and checked with protected fields
off-frame. Preserve **Stavos** and the punctuation in **Charles H.C. Mills**.

| Source | Selected rows | Next action |
| --- | --- | --- |
| [Printed p. 322](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=322) | 32, 35–40, 42–44, 46 | Request individual Box 527 jackets. For Anne Milliken ask specifically for the civilian application and transfer chronology; for Gerrish Milliken ask for the signed suffix and appointment. |
| [Printed p. 323](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=323) | 1–4, 7–10 | Verify Hiram Mills's school or other civilian work and request unit or branch for the officer cases. Do not infer an Allied nationality for Ian I Milne. |

The [HQ card finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
gives Box 100, Job M-112, Army enlisted roll 9, officer roll 19, and
naval officer roll 23 as surname-range leads. These are not individual
card discoveries, and no original personnel jacket was inspected.

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original file review | 8 |
| Verified employment or self-employment | 784 |
| Verified affiliation | 1,961 |
| Requires archival review | 12,333 |
| Negative-protocol dispositions | 993 |
| Negative dispositions with one nonplanned log | 627 |
| Known commissioned within that one-log group | 85 |

Apply to a writable Batch 1275 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box527-recheck_batch-1276_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The [coverage report](research_coverage.json) has exact statuses and
confidence counts. A first source inspection is not a completed
research protocol or a reviewed original file.

Replay left **19** unique attempt logs and **four** claims (one high and
three qualified medium) with no change to printed values or link
membership. The existing Bryn Mawr and Navy organization records were
reused. None of the ten populated protected values appeared in the
bundle or report. SQLite integrity and foreign-key checks and all
**891** Python tests passed. The next all-personnel selection begins
on page 323, Box 528, row 12; the commissioned selection starts in that
box at row 18. The public site was not rebuilt or redeployed.
