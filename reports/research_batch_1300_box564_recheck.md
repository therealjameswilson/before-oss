# Batch 1300: Box 564, Ringling-Barnum and a documented transfer

Rechecked **18** original one-log negative dispositions. One now has
a verified employer, four have occupation-only findings, three need
temporal review, six need identity review, and four explicitly require
archival review.

## Henry Ringling North

The [National Park Service's OSS history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
identifies Lieutenant Henry Ringling North, agreeing with the indexed
initial, lieutenant grade and OSS context. The [1942 company route
book](https://classic.circushistory.org/History/RBBB1942.htm) and
[contemporary trade coverage](https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1942/Billboard%201942-04-18.pdf#page=56)
identify his civilian role as vice president and assistant to the
president of **Ringling Bros. and Barnum & Bailey Combined Shows, Inc.**
A [January 1943 departure notice](https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1943/Billboard%201943-01-23.pdf#page=36)
reports he had left the circus.

The [1950 Billboard career account](https://www.worldradiohistory.com/Archive-All-Music/Billboard/50s/1950/Billboard%201950-05-06.pdf#page=86)
records earlier printing work in Marion, later work in *The
Billboard*'s Cincinnati office, the return to the circus in 1937,
and the **Naval Reserve call to duty in January 1943**. It places
his OSS assignment after training that spring. The circus is the
last documented **civilian employer**. Naval Reserve active duty
is the probable immediate predecessor; the training station and the
effective OSS orders are unverified.

## Leroi G. Nottoli

The [May 1944 OSS interview at Caserta](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=13)
identifies **Leroy G. Nottoli**, second lieutenant, and agrees with the
index's protected officer reference. The index's *Leroi* and the
interview's *Leroy* are preserved separately. The account explicitly
reports assignment to OSS from **A-2 Section, Mediterranean Allied
Tactical Air Force (MATAF)**. The [Air Force historical study](https://media.defense.gov/2017/Dec/28/2001861687/-1/-1/0/T_0043_STCLAIR_TWELFTH_AIR_FORCE.PDF#page=58)
expands MATAF, not the man's prior title.

Nottoli also reports entering the Army in **November 1940** and
being commissioned through Officer Candidate School in May 1943.
The interview gives incompatible overseas movement dates; neither
is silently corrected or treated as an A-2 start date. No pre-Army
civilian employer is established. Work at the Federal Communications
Commission belongs to the *preceding* interviewee, not Nottoli.

## Matched Army entries

These entries agree on the printed names and exact nonshared
protected references. The following readings follow the
[Army classification manual](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf).

| Indexed name | Army entry | Civilian category |
| --- | --- | --- |
| Steve F. Norsic Jr. | February 11, 1942 | Motor vehicle mechanic or repairer |
| Irving M. Norton | September 21, 1940 | Pharmacist |
| William A. Norton | December 1, 1942 (reserve entry) | General office clerk |
| William A. Notbohm | June 30, 1942 (reserve entry) | General office clerk |
| John J. Novak | July 12, 1943 | Exact code not safely decoded; no occupation claim |
| Chester S. Nowik | August 31, 1942 (reserve entry) | Shipping or receiving clerk |
| Robert P. Noyes | June 23, 1943 | Student |

Norsic and Irving Norton's Army entries predate formal OSS creation;
no unit or direct transfer is inferred. None of these occupation codes
names an employer or school. Edna V. Norton's eligible prefixed-field
comparison, as printed, returned no hit. This does not establish
rank or branch. The [index page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=345)
shelves all 18 at **Box 564, 230/86/37/06**.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 791 (3.3051%) |
| Verified affiliation | 1,996 (8.3399%) |
| Requires archival review | 12,489 |
| Negative-protocol dispositions | 550 |
| Negative dispositions with one nonplanned log | 184 |
| Known commissioned within the one-log group | 13 |

A documented inspection does not prove completed historical
research. See [exact counts by confidence and status](research_coverage.json).
Next: **Box 565, page 345, row 39**. The next known commissioned
one-log filing is **Box 566, page 346, row 22**.

To reproduce against a writable copy of the Batch 1299 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box564-recheck_batch-1300_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

This adds **18** unique research logs, **14** affiliations and
claims (one confirmed, four high and nine medium), and **46**
claim-to-source links. Replay adds no duplicates. SQLite integrity,
foreign keys, printed fields and source-link membership passed.
The full Python suite ran **966** tests successfully. This is the
research checkpoint; public site updates are verified separately.
