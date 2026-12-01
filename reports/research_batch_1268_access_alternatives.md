# Batch 1268: Find work and service evidence despite failed searches

Reviewed **19** of the **32** negative dispositions with logged
source-access failures. The new bundle contains **21** cited findings:
**9** high-confidence and **12** qualified. It preserves the failed
requests as access failures; it does not mark them as negative results
or claim to have inspected any original OSS personnel jacket.

## A 1940 census finding

An [original census schedule](https://nara-1940-census.s3.amazonaws.com/population-schedules/mn/yellow-medicine-county/ed/87-15/m-t0627-01971-00293.jpg)
records **Albert Nordang** as a carpenter in the building trade in
Minnesota Falls Township, Yellow Medicine County, Minnesota. The
entry is on **ED 87-15, sheet 5A, line 14** (T627 roll 1971,
digital frame 293). Both the name and the occupation were checked
against the numbered line on the image. The
[enumerator instructions](https://www.archives.gov/files/research/census/1940/instructions-to-enumerators.pdf#page=16)
explain the PW class as private wage or salary work. The census does
not name the employer, and this dated job is not asserted to be his
last before OSS.

The [county veterans list](https://www.co.ym.mn.gov/vertical/Sites/%7B9E2CF57F-0FF6-475F-BE0E-E5C421454DDB%7D/uploads/Vets_Name_Revised.pdf#page=1)
supports the wartime/locality connection, and the
[wartime roster compilation](https://ossog.info/norway/norso_02.html)
supports the distinctive name in OSS. Neither independently bridges the
census worker to the indexed service reference. The employment finding
is qualified, with **probable** identity for this claim. Box 563 remains
the next stop for signed locality, earlier employment and an initial
military assignment.

## Army evidence with its date limits

The [Army enlistment data](https://catalog.archives.gov/id/1263923)
gave **18** exact, nonshared name-and-field returns previously accepted
for identity. This batch rechecked each return against the pinned file
and kept regular enlistment and reserve layouts separate. The official
[layout documentation](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf)
and [civilian code tables](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
were checked before interpreting categories. Exact codebook images are
identified at claim level.

- Five Army entries predate the [creation of OSS](https://www.archives.gov/research/military/ww2/oss/timeline)
  on June 13, 1942: **Benjamin B. Null**, **Herbert J. O'Brien**,
  **Joe P. Nogay**, **Arthur R. Oldrey** and **Howard T. Newsom**. The
  dates do not establish a particular unit, uninterrupted transfer or
  the person's earliest involvement in the predecessor COI.
- Four civilian categories were recorded before OSS existed:
  general farming (Null), office clerical work (O'Brien), drafting
  (Oldrey), and general farm labor (Newsom). Newsom's later oil-tool
  work is not projected backward, and no oil-company employer was added.
- Eleven later civilian categories are qualified because the
  first OSS date is unknown. For example, the reserve cards
  distinguish radio operation (Charles H. New) from radio or
  phonograph manufacturing (Guy H. Nicholson). Donald W. Obenshain's
  code records a student category, not an institution or an enrollment
  period. Three other numeric values were not assigned civilian
  occupations or presumed unemployment.

For reproducibility, the reviewed SHA-256 values were:

| Source | SHA-256 |
| --- | --- |
| Census frame 293 | `21378de441a996dbbeaf89152e96beb43836ed1770e4562d7c5fa211c0105c2d` |
| Army code tables | `5197b7d45d609012ee489f3d8fb8447b0f7a112f36cc2c5b020a64c9a10222a2` |
| Army layout documentation | `1aed7d9b86303afea93c69c04f77d0845bb8966c7fd97568c24181b36a9555ea` |

## Checkpoint

All **23,978** printed rows remain linked. All **23,933** active profiles
have a recorded attempt, first inspection and archival assessment.
**1,956** now have a verified affiliation or status; **781** have
verified employment or self-employment. **12,265** profiles are in
archival review, **1,106** remain in the negative protocol cohort, and
**13** of those still have a recorded source-access failure. The
[working coverage report](research_coverage.json) contains full counts.
The public release remains [Batch 1264](release_batch_1264.md).

The 19 attempts and 21 claims remained unique on replay. SQLite
integrity and foreign-key checks, a protected-field comparison of the
reviewed artifacts, and all **870** Python tests passed.

Replay the [reviewed evidence](../research/evidence-access-alternatives_batch-1268_2026-12-01.json)
against a writable copy of Batch 1267:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-access-alternatives_batch-1268_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" --limit 13
```
