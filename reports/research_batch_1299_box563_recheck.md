# Batch 1299: Box 563, induction records and unlinked namesakes

Rechecked **16** negative dispositions with one nonplanned research
log. Eight now need identity review, two need archival review, four
have occupation-only results, and two need temporal review. No new
employer was verified.

## Earlier evidence

**Ira E. Norrell** enlisted on **March 14, 1945**, according to
the [matched Army record](https://catalog.archives.gov/id/1263923).
The [March 22 Big Spring Daily Herald](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/cf3564b5-b730-4b42-8bc1-b3aa9393c6d3/content#page=9)
reports his Army induction in the March draft call. The transfer
mentioned there is a Selective Service registration transfer from
Brownsville; it is not a transfer into OSS. The Army civilian
code is for carpenters. A [later newspaper obituary](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/222328f9-6318-4101-b73f-327fd59d7219/content#page=2)
corroborates the trade, not a specific employer, job date or military
sequence. Do not classify him as self-employed or in the oil industry
on this evidence.

**Harold E. Nordblom** enlisted on **January 6, 1943**. His Army
card records the civilian category of farm manager or foreman.
The [1944 OSS report](https://www.elia.org.gr/userfiles/pdf_archieve/1944%2011-1744%20OSS%20Missions%2C%20SOE%2C%20Georgiades%2C%20Pericles%2C%20Helios%20%5B25%20pgs%5D%20226-210-WN15277%20%28Admin%29.pdf#page=20)
places him in the Cyprus mess while in OSS. This does not make
mess work his civilian occupation or document the first OSS orders.

Four more exact protected-field matches give only categories at
the recorded Army entry date, not named employers or schools:

| Indexed name | Army card date | Civilian category |
| --- | --- | --- |
| John B. Nordmann | December 1, 1942 (reserve entry) | Student |
| Frederick C. Nordsiek | May 16, 1945 | Student |
| Kenneth R. Nordwall | April 5, 1943 | Mechanic or repairer, not elsewhere classified |
| Maurice O. Normandin | November 9, 1943 | Laboratory technician or assistant |

Category readings follow the [Army classification manual](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).
Reserve entry is not an active-duty date.

## Leads not adopted

- The [Navy's history of *Boxwood*](https://www.history.navy.mil/research/histories/ship-histories/danfs/b/boxwood-i.html)
  gives a same-initial lieutenant in charge in July 1941. The
  rankless, unnumbered **Robert W. Nordstrom** OSS filing has no
  independent bridge to him. No naval affiliation was imported.
- The [German institutional biography](https://www.bundesstiftung-aufarbeitung.de/de/recherche/kataloge-datenbanken/biographische-datenbanken/albert-norden)
  establishes wartime publishing for an **Albert Norden**, but
  neither it nor the federal document about that editor connects
  him to the rankless index filing. A 1941 Gazette notice for
  Violet Phyllis Norbury is likewise not linked to the indexed
  **Phyllis Norbury**, or to a job.
- The 1945 Army Register's searchable text did not corroborate
  the name-and-reference combinations for **John F. Norman**,
  **John Norris**, or **Marshall G. Norris**. Search absence is
  not proof of no commission. The original protected values
  and grades remain unchanged.

The 16 reviewed rows appear in [Box 563](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=344)
on printed pages 344–345, shelf **230/86/37/06**. As an additional
source check outside the 16 dispositions, the [original Albert
Nordang census frame](https://nara-1940-census.s3.amazonaws.com/population-schedules/mn/yellow-medicine-county/ed/87-15/m-t0627-01971-00293.jpg),
ED 87-15, sheet 5A, line 14, confirms the existing qualified claim
of wage-earning carpentry in building construction. The employer
is not named; no duplicate claim was added.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,992 (8.3232%) |
| Requires archival review | 12,485 |
| Negative-protocol dispositions | 568 |
| Negative dispositions with one nonplanned log | 202 |
| Known commissioned within the one-log group | 19 |

An inspection is not proof that every protocol step was completed.
[The coverage report](research_coverage.json) gives all confidence,
status and category counts. The next one-log review starts at
**Box 564, page 345, row 5**, or **row 6** for known commissioned
officers in that queue.

Replay on a writable copy of Batch 1298:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box563-recheck_batch-1299_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay added **16** unique logs, **eight** medium-confidence claims,
and **33** claim-to-source links. It added no duplicates on
re-import. SQLite integrity and foreign-key checks passed. Printed
fields and source-link membership were unchanged; six identity
annotations were enriched. All **963** Python tests passed.
The public site was not rebuilt or redeployed in this batch.
