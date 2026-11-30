# Batch 1127 — page 217 opening checkpoint

Page 217 has **3/46** rows with a saved first review, including one
profile reviewed before this checkpoint. **43** await a first review.

- **Hideo Hoshide (pp. 207/2 and 217/6):** Both printed rows share
  the same private service identifier and point to the same record in
  the official [Army enlistment file](https://catalog.archives.gov/id/1263923).
  The rendered page 217 shows Hoshide, Hideo; the separately rendered
  p. 207 has Hideo in the last-name column and Hoshicle in the
  first-name column. The Army form, [Courier masthead](https://downloads.densho.org/ddr-densho-96/ddr-densho-96-698-mezzanine-d2cf279e2e.pdf)
  and [first-person OSS account](https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-185-6-transcript-6b3818fc83.htm)
  agree on the identity. Both printed rows and both box locations remain
  in the database. One profile uses the documented spelling, retains the
  original profile ID and has a redirect from the alternate ID. The
  prewar Courier job still counts once. Hoshide recalls
  [work at the Pinedale Logger](https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-184-41-transcript-31855d67cc.htm)
  and [sports editorship at the Tulean Dispatch](https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-184-44-transcript-55875221a9.htm).
  The camp newspaper roles are affiliations, not assumed employment.
  The oral history places recruitment discussions before the move to
  Minidoka, and reporting later; the Minidoka mastheads alone do not
  establish the last role before OSS. Check both files for the dates.
- **Charles W. Hostler (p. 217/9):** The [Air Force Aid Society biography](https://afas.org/wp-content/uploads/2017/08/HOS-HOSTLERBIO.pdf)
  states that the OSS recruited him while he was an Army Air Forces
  captain in November 1943. [SDSU](https://business.sdsu.edu/centers-institutes/hostler/charles-hostler)
  documents UCLA graduation in January 1942 and entry as a second
  lieutenant; an [OSS record](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf)
  corroborates the military identity. The predecessor is a military
  assignment, not a civilian employer; UCLA is student status. The
  recruiting month is not an effective transfer date or evidence of a
  more specific wartime unit.

Local totals: **23,978/23,978** linked index rows, **23,933** active
person entities, **20,888** with a saved attempt (**87.2770%**),
**652** with verified named employers (**2.7243%**), **1,489** with
verified affiliations (**6.2215%**), and **19,603** assessed for
archival follow-up (**81.9078%**). **3,045** await a first review;
**11,320** are marked as requiring archival review. There are
**714** possible duplicate groups, **10,165** citations and **5,963**
source documents. All claim types: **2,093** confirmed, **6,313**
high, **3,993** medium, **531** low, **509** conflicting and **5**
unresolved. These are not counts of unique employers.

All **585** Python tests, the **200-profile** audit, SQLite integrity and
foreign-key checks, and scratch public redaction passed. On replay,
Hoshide still has two source links and two attempts, and the retired
entity has no queue entry. The scratch projection changed only the
Hoshide and Hostler profiles and replaced the redundant entity with a
redirect. Batch 1126 remains the published snapshot.

Resume from protected backup `batch1127-page217-opening.sqlite`.
Replay against the Batch 1126 database after checkpointing official
Army candidates for page 217. The generator verifies the protected
match without printing it.

```bash
python3 -m scripts.generate_batch1127_page217_opening --db /absolute/path/to/working.sqlite
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page217-opening_batch-1127_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/review_decisions_2026-11-30_batch1127_page217_opening.csv
```
