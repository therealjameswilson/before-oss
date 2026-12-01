# Batch 1267: Reopen the remaining negative dispositions with no rejection note

Reviewed all **22** cases flagged by the previous audit: seven on
printed page 327 and 15 on page 335. Each now has an individual
source-review log, a reason no candidate was adopted, and a specific
archival question. All 22 moved to `requires_archival_review`. No
employer, job, military assignment or variant was inferred.

## What the records establish

- The pinned [Army enlistment file](https://catalog.archives.gov/id/1263923)
  was scanned for literal names and eligible private fields. The complete
  fields for Edward J. Murphy and Guy E. Murray returned no match; two
  shorter, comparison-only officer leads likewise returned none. Neither
  result excludes wartime service. Among literal name records, **130**
  agree on Edward's middle field; **293** agree on John J. Murphy's.
  These are Army data rows, not identified people or corroborated
  matches.
- The [National Park Service account](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  names a different OSS captain, **Raymond E. Moore**. This evidence does
  not establish an employment or education history for **Emmett E. Moore**.
- Readable text in the [July 1943 Navy register](https://www.ibiblio.org/hyperwar/AMH/USN/Naval_Registers/1943.pdf)
  and [1941 Naval Reserve register](https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USNR-1941.pdf)
  returned no literal Willis Murphy entry. This is not a finding about
  all editions or original Navy service records.
- The index images support **Margeret** as printed and show **“also
  AS”** as the full visible notes cell for Ione M. Murphy. No alias
  was adopted. The [contemporary grade definitions](https://www.govinfo.gov/content/pkg/FR-1941-04-26/pdf/FR-1941-04-26.pdf#page=17)
  establish the general CAF classification, not an employing office or
  title. The index prints **CU-3** for Morris F. Murray; its meaning was
  not established here.

## Box-level pull packet

[RG 226, Entry A1-224](https://catalog.archives.gov/id/1593270).
The numbers in parentheses are body rows on the noted PDF page. See the
[reviewed bundle](../research/evidence-rejection-followup_batch-1267_2026-12-01.json)
for a specific research question per jacket. Request applications,
personal or occupational histories, and relevant dated appointment or
transfer orders; no sensitive personal records are sought.

| Box | Printed page | Jackets |
| --- | ---: | --- |
| 534 | [327](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=327) | Regina Mooney (4); Bernice V. Moore (10); Douglas S. Moore (15); Emmett E. Moore (18); Ernestine M. Moore (19) |
| 535 | [327](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=327) | Justine Moore (32); Margeret A. Moore (33) |
| 546 | [335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335) | Dorothy C. Murphy (2); Edward J. Murphy (3); Gerald R. Murphy (4); Ione M. Murphy (5); John A. Murphy (8); John J. Murphy (9) |
| 547 | [335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335) | John D. Murphy (10); John R. Murphy (11); Virginia R. Murphy (15); William B. Murphy (17); Willis A. Murphy (18); Cathleen Murray (20); Guy E. Murray (22); Morris F. Murray (30) |
| 548 | [335](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=335) | Margaret J. Musgrove (43) |

The [headquarters finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf)
supplies seven secondary leads in **UD-WX 1567, Box 100**:

- **Roll 10**, enlisted morning report cards: Edward J. Murphy and Guy E. Murray.
- **Roll 19**, officer personnel cards: Douglas S. Moore, Emmett E. Moore, Gerald R. Murphy and John J. Murphy.
- **Roll 23**, naval officer cards: Willis A. Murphy.

These are alphabetical search locations, not evidence that the cards
are on the rolls. No personnel jacket or card on these rolls was viewed
and no archival request was sent.

## Checkpoint

**23,978** printed rows remain linked; all **23,933** active profiles
have a first source inspection and an archival assessment. The working
database has **781** verified employers or self-employment results and
**1,951** verified affiliations or statuses. **12,262** profiles now
require archival review. Among **1,125** remaining negative protocol
dispositions, **zero** have a blank rejection field and **32** still
have a recorded access failure. This does not independently certify
every step in those protocols.

All **869** Python tests passed, as did SQLite integrity and foreign-key
checks, a two-import replay with no duplicate attempts, and a scan
against the protected values for every linked index row in this batch.
Full confidence and status counts, with **13,202** citations and
**8,184** distinct source documents, are in the
[working coverage report](research_coverage.json).

The release remains [Batch 1264](release_batch_1264.md). To replay
the research changes from a writable copy of Batch 1266:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-rejection-followup_batch-1267_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" --limit 0
```
