# Batch 1271: Revisit eight page-44 cases

Eight profiles on printed page 44 had one nonplanned review log
and a negative-protocol disposition. Each now has a second review
outcome. **Seven** need original-file examination, and **one** needs
identity review. No original OSS file was inspected, no entities were
merged, and no new employer or immediate transfer was established.

## Boote: reported education, not employment

The original [Chemical & Engineering News notice](https://pubs.acs.org/cenear/article-pdf/61/18/46/11180279/cen-v061n018.p046.pdf#page=1)
was visually inspected at p. 46, middle column, in the May 2, 1983
issue. It names **Robert O. Boote**, explicitly places him in the
Army in OSS, and reports a Georgia Tech graduation in 1941. The
uncommon exact name and explicit OSS link support high-confidence
identity, not a confirmed officer-reference match. The wartime
major rank reported in the notice is not copied into the blank
printed rank field or used to infer a pre-OSS Army assignment.

The [June 9, 1941 commencement program](https://hdl.handle.net/1853/77518)
did not return a literal Boote match in the nine-image text search.
The rendered chemical engineering list on printed p. 5 was also
inspected. This one program cannot establish that Boote did not
graduate. The education claim remains **medium confidence**; exact
term, degree and enrollment dates are not asserted. The relationship
is student, with no civilian employer counted. The printed program
uses **Georgia School of Technology**, and the
[institutional history](https://www.gatech.edu/about/history-traditions)
dates the change to Georgia Institute of Technology to 1948. The
later name is preserved as found in the obituary.

Box 68 and the college graduation ledger or supplements are the
next sources. Do not project his postwar company back to 1941 or
treat wartime OSS service as proof of an earlier Army posting.

## Separate the namesakes

The left-hand index cells were visually checked on the source PDF
with the protected column off-frame. Name-only comparisons used
the pinned [Army merged file](https://catalog.archives.gov/id/1263923),
**9,200,232** electronic records. Middle-initial counts are counts
of records, not people. The one exact field comparison and one
one-zero machine comparison returned no hit. Neither is a universal
search for Army or OSS service.

| Row | Box | Finding and remaining question |
| --- | --- | --- |
| 18 | 68 | William J. Boone Sr.: 107 Army records in the literal name band, ten agreeing on middle initial. This does not compare the suffix. Seek signed full name, branch and locality. |
| 22 | 68 | George C. Boosalis: the rendered letter is C; the [Greek Operational Group roster](https://ossog.info/personnel.html) says George G. The comparison did not bridge them. Ask for signed initial, branch, unit and reference. |
| 24 | 68 | Robert O. Boote: obituary and commencement research as above. Seek degree ledger and entry or transfer orders. |
| 25 | 68 | Alfred W. Booth: the index has no suffix, while the one Army name and initial candidate carries Jr. Neither absence nor addition proves identity. Seek signed spelling, localities and branch. |
| 26 | 68 | Edwin R. Booth: two Army same-initial records, no bridge to the indexed field. Check the protected reference and signed appointment before adopting any work history. |
| 27 | 68 | Joel C. Booth: [postwar Oregon newspaper context](https://oregonnews.uoregon.edu/lccn/2019260070/1952-03-13/ed-1/seq-2/) does not establish a link. Seek middle name, branch and residence. |
| 36 | 69 | Arthur R. Borden Jr.: the index prints Maj. Two Army literal-name returns have different middle initials. A [postwar dictionary citation](https://www.jstage.jst.go.jp/article/elsj/33/2/33_307/_pdf#page=33) is not a military or employment bridge. Seek commission, branch and signed reference. |
| 38 | 69 | Thelma Bordern: preserve the printed surname. Borden and Bordner are search variants only; request a signed application or appointment to verify the name. |

The [OSS HQ card finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
gives roll 2's enlisted name range (image 2) and roll 16's beginning
Army officer range (image 3). These are routing leads conditional
on personnel status; no individual card was verified.

## Coverage and replay

| Measure | Working checkpoint |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a recorded first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Original file reviewed, by active profile | 8 |
| Verified employment or self-employment | 783 |
| Verified affiliation | 1,959 |
| Requires archival review | 12,280 |
| Negative-protocol dispositions | 1,085 |
| Negative dispositions with one nonplanned log | 719 |
| Known commissioned within that one-log group | 91 |

One medium-confidence claim was added. Employer claim counts did
not change. The [full coverage report](research_coverage.json)
records all current statuses and confidence counts. The public
site remains at [Batch 1264](release_batch_1264.md).

Apply to a writable copy of Batch 1270:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-page44-recheck_batch-1271_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Page 74 / Box 114 starts the next selection. Use `--commissioned`
for the commissioned subset without changing the all-personnel
default. The count of log entries is an audit signal, not proof
that the earlier protocol was incomplete.

Replay left **8** unique new attempt logs and **1** claim. The durable
checkpoint passed SQLite integrity and foreign-key checks; none of the
four populated protected references appeared in the review artifacts.
All **879** Python tests passed in the ordinary runner. An old,
rebuildable site preview in the temporary checkout was removed to
recover about 540 MB and let SQLite finish saving the checkpoint.
No live site files or research inputs were removed. No new site build
or deployment was run for this batch.
