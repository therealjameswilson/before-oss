# Batch 1309 — Box 573

Reviewed December 3, 2026. Box 573 is printed on
[page 350, rows 7–26](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=350),
at **230/86/37/07**. This recheck covers **19** of the box’s **20**
profiles, including all **5** that had only one nonplanned log for their
negative disposition. Colonel Joseph H. Omalley’s already-confirmed
Military Academy and cavalry evidence was not changed.

## Findings and limits

- **Walter A. O’Meara took leave from J. Walter Thompson to serve
  with OSS.** A [May 21, 1943 trade notice](https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-05.pdf#page=123)
  reports his return to the agency from that leave. The claim moves
  from medium and probable to high confidence and explicitly
  immediate, without changing the existing claim or affiliation IDs.
  The [Minnesota Historical Society finding aid](https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/00076.html)
  documents his 1942 plans-board appointment in New York separately
  from his earlier work in the Chicago office, before his 1932 move
  to Benton & Bowles. The Chicago start year and the precise OSS
  accession date are still uncertain. The December
  [Office of Price Administration appointment notice](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-12-27-BC.pdf#page=62)
  is later context, not a pre-OSS affiliation. It also names the
  **Fond du Lac Commonwealth** as an earlier newspaper workplace.
  That single-source finding stays qualified; no job title or
  tenure dates were inferred.
- **Harry A. Olwell** has a matched **May 5, 1942** U.S. Army
  entry, before OSS but after COI began. The civilian card category
  concerns accountants and auditors; it does not name a client,
  firm, or government office. **John M. Omalley** and **Robert C.
  Omalley** have matched **March 11** and **May 10, 1943** entries
  respectively. Their categories denote bookkeepers and non-bank
  cashiers, and sales clerks. These do not establish a workplace,
  assignment sequence, or last civilian employer.
  [Army collection](https://catalog.archives.gov/id/1263923);
  codebook [image 170](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170)
  and [image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171).
- **John P. Olson** and **Robert A. Olson** match January 1944
  Army entries with the **student** code. Neither record names a
  school, degree or employer, and the entry date alone does not
  establish either person’s transfer sequence.
  [Amended codebook, image 304](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304).
- **John E. Olson** remains separate from the Box 572 **John E.
  Olsen** despite their shared protected reference. **Carla A. Oman**
  remains the printed spelling; the card for Carl is not used to
  assign Carla a civilian occupation. **Donn M. Omeara** has a
  mismatched Army reference as printed. A different Army candidate
  and a [March 1943 Bard College committee listing](https://www.bard.edu/library/archive/newspapers/students/Bardian/1943/BA43_03_04.pdf#page=12)
  give concrete leads for the signed-file review, but do not establish
  the index identity or a pre-OSS student affiliation.
- **Lois Olson’s** printed `aka Regi` note is preserved without
  expanding the alias. No rank or dates were inferred from the
  postwar [Malcolm B. O’Melia personnel directory](https://www.rcmcollection.com/archives/45th-div-roster-dec-1951.pdf#page=4).

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with source inspection and archival assessment | 23,933 / 23,933 |
| Original OSS personnel files logged as reviewed | 8 |
| Profiles with verified employment or self-employment | 795 (3.3218%) |
| Profiles with a verified affiliation | 2,013 (8.4110%) |
| Profiles in requires-archival-review status | 12,548 |
| Negative-protocol dispositions | 403 |
| Negative dispositions with one nonplanned log | 37 |
| Known commissioned in that single-log subset | 0 |
| Citation records / unique source documents | 14,052 / 8,509 |

The verified-employment headcount did not change because O’Meara
already had verified earlier employers. The immediate classification
did change. Counts do not imply that all inspected profiles are
completed histories. Next in the single-log recheck queue:
**Box 574, page 350, row 34**. The
[coverage report](research_coverage.json) gives full status and
claim-confidence distributions.

Use a writable copy of the Batch 1308 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box573-recheck_batch-1309_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

This batch applied **19** attempt logs, added **12** claims (two high,
ten medium) and upgraded **one** claim from medium to high. It added
**14** citation records representing **6** newly represented
documents and one organization. The public website was not redeployed.

Repeat imports did not duplicate attempts, affiliations or claims.
The SQLite integrity and foreign-key checks passed, and the original
rows, person links and page QA did not change. None of the 13 scoped
protected references appeared in the checked artifacts. All seven
checks in the 200-profile audit and all **1,000** Python tests passed.
The gender stratum could not be verified from the index and was not
inferred from names.
