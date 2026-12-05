# Batch 1361: Box 625 documentary review

Reviewed **29** filings at **230/86/39/01**: printed p. **371**, row **36**,
and p. **380**, rows **3–30**. The two page regions were checked in
rendered name/rank and box/notes crops. No printed field, person mapping,
or manual-review flag changed. The clipped notes remain literal.

## Findings

- **Thomas F. Purner Jr.** The pinned [Army enlisted file](https://catalog.archives.gov/id/1263923)
  has a single Purner record with his complete name and suffix: entry on
  **20 January 1942** and a civilian category of **Secretaries**, with
  no employer named. The separately printed OSS field is an officer-field
  comparison, not the match basis for this enlisted card. A [declassified
  CIA history draft](https://goodtimesweb.org/covert-operations/2015/cia-nazi-collaboration.pdf#page=88)
  cites a September 1945 OSS document by Purner Jr., providing the
  independently documented suffix and OSS context. The [Fort Sill
  compilation](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=29)
  lists him under Class 27-42, but omits the suffix and is published only
  as qualified training evidence. No first OSS order is documented. The
  [Beech-Nut patent](https://patentimages.storage.googleapis.com/54/be/69/688d30d78de5ca/US2305467.pdf#page=4)
  neither links the inventor to the OSS officer nor proves employment by
  the assignee. It is not attributed.
- **Antoon N. A. Puntman.** The [Dutch archive’s London ministry inventory](https://www.nationaalarchief.nl/onderzoeken/archief/2.13.71/invnr/2.18.2.4?page=53),
  item **2.13.71/2805**, links the full name to a documented alias. A
  [retrospective Nijmegen account](https://sites.google.com/view/titmouse-3witches-josvanhaeren/originele-tekst-van-opa-jos/de-heer-fisher---gdn)
  reports he co-led the local district of **Geheime Dienst Nederland** in
  1944. This is a qualified resistance affiliation, not paid employment.
  It precedes his documented 1945 OSS mission; the date of his first OSS
  appointment is unknown. The original appointment, Dutch ministry file,
  and [Waalbrug inquiry](https://www.nationaalarchief.nl/onderzoeken/archief/2.13.128/beschrijving/appendices)
  agenda item **342** remain to be examined.
- **Army cases.** Eight eligible exact comparisons returned agreeing names;
  **seven** supplied new dated entries and coded civilian observations.
  Plunkett’s second filing was checked without duplicating his existing
  Army and transportation records. Pumphrey’s December 1942 card is a
  reserve record, not an active-duty assignment; his student category names
  no school. Pulling’s machinery-oiler category is not evidence of work
  for an oil company. None of these Army cards names a civilian employer.
- **Withheld leads.** A zero-padded comparison for Jerry Pulpan agrees on
  name but has an internally implausible year-of-birth punch. The press
  reference does not bridge the filed identity. For Louis A. Punzirudu,
  repeated-digit hypotheses return one agreeing and one differently named
  card. Keep his printed overlength field unchanged and the likely lead
  private until verified. Udom Pupadhana does not inherit study evidence
  from a distinct filing, and the Purdum/Perdum conflict remains unresolved.

## Checkpoint and QA

The reviewed import added **29 attempts**, **18 affiliations**, and
**21 claims**: **3 high**, **17 medium**, and **1 withheld low-confidence
identity lead**. It added **53** claim-to-source links and **9** distinct
source documents. The public projection adds **20** claims. Batch
dispositions: **16** archival review, **10** temporal review, **2**
identity review, and **1** conflicting sources. Those are research
dispositions, not a count of newly found employers.

Working totals: **23,978** linked index rows; **23,932** profiles with
documented source inspections and archival assessments; **805** verified
employer profiles (**3.3637%**); **2,096** verified affiliation profiles
(**8.7581%**); **12,070** in requires-archival-review status. There are
**15,245** citation records and **8,929** unique source documents.
See the [coverage breakdown](research_coverage.md) for all status and
confidence counts.

The import passed SQLite integrity and foreign-key checks; re-import
retained the same evidence counts. All seven checks in the stratified
[200-profile audit](profile_audit.md) passed. The checkout passed **1,249**
tests, with one skipped private database fixture that passed separately.
The staged static data matched all **67** manifest assets
(**192,951,200 bytes**; SHA-256
`68e074493b29261367f139c6acb38b59a0e65b879e21400b510aecc09fb3fe97`).
The redaction audit found zero unexpected service identifiers across **69**
staged public artifacts. The production site remains on [Batch 1360](release_batch_1360.md).

Resume from the closed `batch1361-box625-recheck.sqlite` checkpoint, or
import the reviewed bundle into a private copy of the Box 624 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box625-closeout_batch-1361_2026-12-05.json
```

Next: **Box 626**, **23** filings, printed p. **380** rows **31–46** and
p. **381** rows **1–7**.
