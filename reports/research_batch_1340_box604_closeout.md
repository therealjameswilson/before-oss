# Batch 1340: Box 604 documentary review

**December 3, 2026.** Reviewed all **25** printed filings at location
230/86/38/05: [p. 368, rows 27–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=368)
and [p. 369, rows 1–5](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=369).
Redacted page images confirm the preserved grade and routing, including
the literal notes **Also Fra**, **Also 313**, and **Also 601**. No original
personnel jacket was opened.

- **Steve Picinich:** The [Camp Hood Panther, September 30, 1943](https://tankdestroyer.net/images/stories/ArticlePDFs2/CHP_Issue_28_Vol._1_9-30-43.pdf#page=1)
  names him in 662nd Battalion reporting. It records selection for
  Army Intelligence School, not attendance. An exact Army card dates
  his 1942 enlistment and gives a broad metal-products category, not the
  name of the plant. The [OSS roster](https://ossog.info/personnel.html)
  does not date his first OSS assignment.
- **Lydia I. Pickup:** An [interview in The Louisiana Engineer](https://lef.les-state.org/wp-content/uploads/2026/08/1965.pdf#page=26)
  describes her early secretarial work at an unnamed insurance firm.
  The [Society of Women Engineers history](https://alltogether.swe.org/2025/07/sisters-in-service-swe-presidents-in-the-military/)
  places her secretarial work before WAVES enlistment in December 1942.
  Both findings are qualified because the record linking this biography
  to the indexed CAF-5 appointment is still missing. Her later published
  Boeing work is not presented as an earlier employer.
- **Lawrence Pickard:** A [1946 Broadcasting trade notice](https://www.worldradiohistory.com/Archive-BC/BC-1946/1946-02-25-BC.pdf#page=68)
  reconfirms the existing Herald-Statesman employer before Army entry.
  It places WOR after his release. The wartime sequence of the 82nd
  Airborne and OSS remains unproven.
- **Sidney R. Pickus:** Both printed rows remain; the existing shared
  profile gets one documented reserve-entry finding and one research
  outcome. **Edward J. Piekanski** and **Edward J. Pikanski** remain
  separate pending a comparison of Boxes 604 and 605. A second, different
  name on Germain V. Pichon’s Army reference was not accepted as his
  record. Joel J. Picard’s matching June 1946 Army card is too late to
  establish work or duty before OSS.

Added **12 qualified claims**, **36 claim-to-source links** and **24**
person-level research outcomes. Dispositions: **11** identity reviews,
**6** temporal reviews, **5** archival reviews, **1** unresolved conflict,
and **1** previously verified employer retained. Working counts:
**14,811** citations to **8,751** distinct documents.

All **23,978** source rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. This is not
full protocol completion. **799 (3.3386%)** have verified employment or
self-employment; **2,052 (8.5743%)** have verified affiliations; **12,277**
remain in requires-archival-review status. No qualified claim entered
default verified-employer analytics.

SQLite integrity, foreign keys, repeat import, protected-field exclusion,
preserved source rows and links, and the [200-profile audit](profile_audit.md)
passed. The saved checkpoint was also verified with its write-ahead log
empty. Next is **Box 605**, p. 369 rows 6–35, at the same archival location.
The [public snapshot](release_batch_1320.md) is unchanged.

All nine files in this checkpoint were checked against the raw and
normalized protected reference values of Box 604 and the cited Box 605
filing. No reference value was present. The generator records ISO dates
and confirmed occupational codes, not raw Army card values.

All **1,147** Python tests passed: **1,146** with the local exclusive-lock
workaround for temporary test databases, and the concurrent-reader test
with normal locking. No production database settings were changed.

To resume locally, use `batch1340-box604-recheck.sqlite` as the previous
checkpoint. To reproduce it, run `python3 -m oss_research --db "$NEXT_CHECKPOINT"
import-reviewed-evidence research/evidence-box604-closeout_batch-1340_2026-12-03.json`
against a private copy of the Box 603 checkpoint. Preserve any committed
SQLite write-ahead log when making that copy.
