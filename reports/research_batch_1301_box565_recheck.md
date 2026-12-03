# Batch 1301: Box 565 single-log dispositions

This recheck covers **12** profiles previously marked
`no_reliable_result_after_protocol` with only one nonplanned research
log. The filings are in **Box 565, 230/86/37/06**, on printed pages
[345](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=345)
and [346](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=346).
The out-of-sequence Box 565 filing on page 338 was already reviewed
in [Batch 1292](research_batch_1292_box553_recheck.md).

## Three matched Army cards

| Person | What the recheck supports | What remains unproved |
| --- | --- | --- |
| Julius Nyarady | The May 1944 [OSS examination-board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=22) explicitly places him in the **U.S. Fifth Army in Italy** immediately before assignment to OSS in March 1944. The matching Army card dates entry to April 6, 1942. The civilian field is 043, decorator/window dresser. | The exact subunit, transfer day, named civilian employer and sequence of the corporal and T-4 grades. The next interview's stonecutting entry is not Nyarady's. |
| Guy T. Nunn | The Army card dates entry to April 24, 1943. The [contemporary fraternity report](https://saearchives.net/wp-content/uploads/2023/10/1945_Aug_the_record_Vol65_No3__.pdf#page=18) prints Guy T. Nunn Jr. and links him to Occidental and the Rhodes award; [Occidental](https://www.oxy.edu/academics/global-engagement/young-initiative/events/unburying-operation-sparrow-dr-jason-bell-oxys) identifies the alumnus's OSS service. A 1939 letter and scholarly biographical directory place him at Merton College, Oxford. | The date of any commission and unit directly preceding OSS. The index reads M/Sgt; the fraternity report calls him captain in 1945. Neither college is an employer. |
| Jose R. Nunez | The matched May 10, 1943 Army record documents the civilian category **449**, printing and publishing occupations not elsewhere classified. | A job title, employer, work dates or the relation of his Army entry to his own OSS appointment. A shared name band is not an identity bridge. |

For Nunn, a [February 1943 contemporary account](https://www.marxists.org/history/usa/pubs/new-masses/1943/v46n06-feb-09-1943-NM.pdf#page=23)
names Guy Nunn as a **War Manpower Commission** minority-groups
representative. The [NPS study](https://ncph.org/wp-content/uploads/2025/03/World-War-II-and-the-American-Home-Front-Volume-2.pdf#page=107)
also points to the October 8, 1942 testimony of Guy T. Nunn in
Box 27 of the Carey McWilliams Papers. The role is a qualified
government-affiliation finding. Without an inspected signed appointment
or continuous chronology, it is not counted as verified named employment,
the last civilian role or the immediate predecessor. His Army category
039 is a broad professional category, not the Commission's job title.
Later UAW broadcasting is not used as pre-OSS evidence.

The index names and ranks and Army codebook images 171 and 173 were
visually checked. The exact Army comparisons use the pinned
9,200,232-record extract. The protected fields are never in the bundle.

## Nine unresolved filings

Amelia O Nuessle, Grace A Nunn, Jean C Nunn, Jeane M Nunn, David T Nutt,
Gloria Nuttal, Margaret G Nyberg, Paul Y Nyden and June M Nygaro need
their original personnel files. The bundle preserves the printed
spellings and documents individual follow-up requests. The Dehn
correspondence finding aid is not proof of Nuessle's earlier employment,
and the later public-welfare reference for Paul Y. Nyden does not
establish an OSS identity or date earlier work.

## Working coverage

| Measure | Total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection and archival assessment | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 791 (3.3051%) |
| Verified affiliation | 1,998 (8.3483%) |
| Requires archival review | 12,498 |
| Negative-protocol dispositions | 538 |
| Negative dispositions with one nonplanned log | 172 |
| Known commissioned within the one-log group | 13 |

One inspection does not establish that research is complete. Exact
counts by confidence and status are in [research coverage](research_coverage.json).
Next: **Box 566, page 346, row 12**; the first known commissioned
one-log filing there is **page 346, row 22**.

## Replay

On a writable copy of the Batch 1300 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box565-recheck_batch-1301_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The import adds **12** unique research attempts, **9** affiliations
and claims (one confirmed, four high and four medium), **32**
claim-to-source links and **25** citation records representing **12**
new unique source documents. Replay adds no duplicates. SQLite integrity,
foreign keys, immutable printed fields and person/source-link membership
passed. All **970** Python tests and all seven checks in a stratified
**200-profile** audit passed. This is the research checkpoint; the
[public site remains on Batch 1300](release_batch_1300.md).
