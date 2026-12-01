# Batch 1269: Recheck the remaining failed-source dispositions

All **13** remaining profiles in the negative-protocol cohort with
logged access failures received an alternative-source review. **Three**
claims were recorded for **two** people: two high-confidence claims
and one qualified claim. The other 11 profiles now have seven original-file
review dispositions and four unresolved identity reviews. Prior
request failures remain in the logs and were not counted as negative
evidence. No original OSS personnel jacket was inspected.

## Shattuck School, not the later school

The Shattuck School annuals document **Arpad Jay Nevada** on the
Faribault, Minnesota, faculty in two academic years:

| Source | Name as printed | Teaching and athletics |
| --- | --- | --- |
| [The Shad, 1931, p. 14](https://online.fliphtml5.com/ogqeh/lkey/#p=20) | Arpad Jay Navada | Latin, French, athletics |
| [The Shad, 1932, p. 14](https://online.fliphtml5.com/ogqeh/wrrn/#p=22) | Arpad Jay Nevada | English, athletics |

Both identify Marietta College as his A.B. institution. The
[Marietta College career note](https://pioneers.marietta.edu/honors/hall-of-fame/arpad-jay-nevada/38/kiosk)
records his 1930 graduation and two years of teaching and coaching in
Faribault. The period rosters resolve that note's garbled Faribault
school name. They do not resolve its description of his later career.
Marietta College is a separate education claim, not an employer.
School years are not exact hiring or separation dates. The unique
literal Army candidate and the college account agree on 1942 military
entry and an athletics background; there is no signed bridge to the
indexed officer assignment. Box 557 remains the route to the later
school, last civilian job and first OSS date.

## U.S. Navy affiliation, with first OSS date unresolved

The Army historical journal [Veritas, endnote 32](https://arsof-history.org/articles/pdf/v11n1_skokoski.pdf#page=15)
identifies **Adolph R. Nowalowski** (its spelling) as one of two sailors
recruited into the joint BARDSEA program.
[Waldemar Grabowski's IPN study](https://przystanekhistoria.pl/download/166/75499/Biuletyn8-92011popr.pdf#page=105)
gives **Adolph R. Nowakowski**, the same colleague and the same
OSS group. The indexed enlisted naval grade also supports the branch.
The qualified Navy finding does not establish whether this was his
first OSS assignment or what the last civilian employer was.
Box 564 and enlisted Navy records, not the naval-officer card roll,
are the next route. The war diary cited by the Army historian is
an additional lead: M1623, roll 9, target 1, vol. 4-A, pp. 124–143.

## Limits of the comparisons

The pinned [Army enlistment file](https://catalog.archives.gov/id/1263923)
was scanned over **9,200,232** records. Two eligible eight-character
exact-field comparisons yielded no hit; seven eligible short-field
machine comparisons yielded one lead. The latter joins Joseph L.
Noel's printed name with a field that requires a zero the OSS
index does not print. It is not independent corroboration; no
identity merge, Army occupation or service date was accepted.
Four Army name-only records share his middle-initial pattern.

Five printed rows were checked against page images: James M Nelson.
III, Arthur H Nielsen (Pvt), Joseph L Noel (Cpl), Adolph R
Nowakowski (SP 1/c), and Cecil f Oelker (2nd Lt). The CAF-2 and
CAF-3 Nelson applications in Box 555 must stay separate. The
Army file and a later journal item both use Cecil E., not the
indexed initial; neither warrants a correction or employment
claim. Namesake and initial-only returns are not identifiers.
The [OSS HQ card finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf)
provides roll ranges, not proof of inclusion or inspected cards.

## Checkpoint and continuation

| Measure | Working data |
| --- | ---: |
| Linked printed rows | 23,978 / 23,978 |
| Active profiles with a recorded attempt and first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Original personnel files recorded as reviewed | 8 |
| Profiles with verified employment or self-employment | 782 |
| Profiles with a verified affiliation | 1,957 |
| Profiles currently in archival review | 12,272 |
| Remaining negative-protocol dispositions | 1,093 |
| Logged access failures in the remaining negative cohort | 0 |

Two separate profiles still have the explicit status
`blocked_by_source_access`. Of the remaining negative cohort,
**727** profiles have only one logged attempt; no one in that
cohort has a logged original-file inspection. Those are audit
priorities rather than evidence that an employer never existed.
The working database has **2,086** employment or self-employment
claims: **111** confirmed, **1,107** high, **856** medium, **6** low
and **6** conflicting. This counts claims, including internal claims,
not unique people or the subset eligible for public analytics.
Full counts are in the [working coverage report](research_coverage.json).
The public directory remains at [Batch 1264](release_batch_1264.md).

The evidence import was replayed with no duplicate claims or attempts.
The durable checkpoint passed SQLite integrity and foreign-key checks;
the 11 populated protected fields were checked against the evidence and
report, with no full-field matches. The three batch tests passed.
The ordinary 873-test local run encountered intermittent
`SQLITE_IOERR_SHMSIZE` errors opening temporary fixture databases.
All **873** passed using SQLite's `unix-excl` VFS only for the
temporary test databases; no change was made to production SQLite.
This batch did not rebuild or deploy the website.

Replay the [reviewed evidence](../research/evidence-access-closeout_batch-1269_2026-12-01.json)
against a writable Batch 1268 copy:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-access-closeout_batch-1269_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" --limit 13
```
