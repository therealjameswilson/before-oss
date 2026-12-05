# Batch 1341: Box 605 documentary review

**December 3, 2026.** Reviewed all **30** filings at location 230/86/38/05:
[printed p. 369, rows 6–35](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=369).
The redacted renders confirm the printed grades and the literal notes
**Folder al** and **Also 331**. No original personnel jacket was opened.

- **Guido Pignatelli:** His signed [1946 career statement](https://upload.wikimedia.org/wikipedia/commons/3/31/NDL9884139_Personnel%2C_IPS_part1.pdf#page=7)
  explicitly records OSS employment in 1943–44. It identifies two
  earlier employers: R. Hoe and Company (secretary, 1923–25) and
  G. M. P. Murphy and Company (brokerage customer representative,
  1935–37). It also describes real-estate work without naming a firm.
  The Harris Upham position in the companion material is not dated
  and is not published as an earlier job. Palermo law study is
  reported rather than verified by a transcript. The Florence
  faculty's [institutional history](https://www.giurisprudenza.unifi.it/upload/sub/guida200607.pdf#page=7)
  puts its opening in 1924; the exact earlier Florence institution
  and any degree remain unverified.
- **Edward J. Pilert Jr.:** A [wartime personnel report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=46)
  agrees on the indexed grade and protected officer reference. It
  describes his civilian occupation as canned-food broker without
  naming an employer or establishing self-employment. It dates Army
  entry to January 1942, Camp Lee commissioning to December 1942,
  and OSS assignment to August 1943. The intervening unit is not
  identified as an immediate predecessor.
- **William H. Pietsch Jr.:** The [Official Army Register](https://www.archives.gov/files/foia/pdf/nprc-crg-part10-508.pdf#page=2)
  identifies the numbered filing and documents cadet entry, a 1943
  West Point degree and his infantry commission. The [CIA museum](https://www.cia.gov/legacy/museum/artifact/uniform-of-oss-col-william-h-pietsch-jr/)
  corroborates OSS service. The adjacent unnumbered filing remains
  a separate research record, with the career evidence attached
  only to the confirmed one.
- The Box 604 **Edward J. Piekanski** filing and Box 605 **Edward J.
  Pikanski** filing still share a protected reference. The Army card
  uses Piekanski; without signed personnel records the files were not
  merged. The Army comparison gives **9** interpreted civilian groups,
  none a named employer. In particular, Albert L. Pilaroscia’s
  filling-station and parking-lot category does not identify work
  for a specific petroleum company or qualify him for the oil page.

Added **28** sourced claims (**7 confirmed**, **1 high**, **20 qualified
medium**), **72** claim-to-source links, and **30** person-level research
outcomes. Dispositions: **3** completed, **1** conflicting, **1** documented
earlier employer, **9** identity reviews, **10** temporal reviews,
**1** occupation-only finding, and **5** archival reviews. Working
inventory: **14,835** citations to **8,763** distinct documents.

All **23,978** source rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. That does
not establish full protocol completion. **800 (3.3428%)** have verified
employment or self-employment, **2,055 (8.5868%)** have verified
affiliations, and **12,266** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, protected-field
exclusion, source row and link preservation, and the [200-profile
audit](profile_audit.md) passed. Next is **Box 606**, p. 369 rows
36–46 and p. 370 rows 1–26, at the same location. The [public
snapshot](release_batch_1320.md) is unchanged.

All **1,152** Python tests passed: **1,151** using exclusive locking only
for temporary test databases, and the concurrent-reader test with normal
locking. The nine proposed files separately passed a scan for raw and
normalized protected fields from Box 605 and the cited Box 604 filing.

Resume from the local `batch1341-box605-recheck.sqlite` checkpoint.
To reproduce it, apply `research/evidence-box605-closeout_batch-1341_2026-12-03.json`
with `python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence`
to a private copy of the Box 604 database. The batch generator uses
ISO dates with the official Army bulk input; protected reference
values are not part of the evidence bundle or generator.
