# Batch 1270: Recover evidence where access was incomplete

The two profiles explicitly marked `blocked_by_source_access` received
new adjudicated outcomes and **five** high-confidence claims. Neither
case supplies an initial OSS assignment date. Neither original OSS
personnel jacket was inspected.

## Robert Newton Walker, Box 813

The [NSA's Friedman correspondence index](https://www.nsa.gov/Helpful-Links/NSA-FOIA/Declassification-Transparency-Initiatives/Historical-Releases/Friedman-Documents/Correspondence/)
lists the declassified A69841 PDF in Folder 367.
A [December 1951 career statement](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/correspondence/FOLDER_367/41732269077150.pdf#page=4)
gives Walker's complete name and six officer-reference digits.
His [March 1951 signed correspondence](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/correspondence/FOLDER_367/41732269077150.pdf#page=14)
repeats the reference. The digits match the nonshared six-digit
field printed in the OSS index after treating the officer prefix as
separate. The indexed name and reference provide high-confidence
identity; the letters do not independently describe his OSS appointment.

The statement documents four distinct affiliations:

| Years as given | Organization | Role | Treatment |
| --- | --- | --- | --- |
| 1933–1937 | Johnstown High School | Government teacher | Earlier civilian work |
| 1937–1939 | University of Virginia | Research fellow | Fellowship; no employment contract inferred |
| 1939–1941 | Wilson College | Assistant professor | Last civilian employer reported before the documented 1941 Army assignment |
| 1941–1945 | U.S. Army Military Intelligence Division | Staff officer | Began before OSS existed; no continuous or direct OSS transfer asserted |

The relevant pages were inspected in the official PDF's document
text, not a search-result snippet. The direct download returned HTTP 403 and
the browser view did not render a scan. The retained evidence is a
summary and page citations only. No home contact information or full
officer reference was retained in the batch. The Wilson College
archives are a follow-up for exact dates and subjects, not independent
confirmation of the appointment. Box 813 remains the route to the
first OSS orders and the relationship between the two wartime offices.

## Robert D. Creaven, Box 153

An exact, nonshared name-and-reference comparison in the
[Army enlistment data](https://catalog.archives.gov/id/1263923)
recovered a regular enlistment-layout entry dated **February 17, 1941**,
before the formal establishment of either COI or OSS.
[NARA's chronology](https://www.archives.gov/research/military/ww2/oss/timeline)
sets out the two establishment dates. The Army record documents
enlisted service by that date but not first enlistment, unit or
the date of any transfer. The qualified civilian carpenter category
remains separate and still does not identify an employer.

[Hoover item 69085.159](https://digitalcollections.hoover.org/objects/73283/oss-board-of-officers-cairo-report)
still restricts the May 1944 report to its on-site reading room.
Only its item description and access notice were consulted. Search-indexed
transcript fragments are not accepted as evidence. The profile now
records the available Army finding and archival review as the next
step; this does not remove the access restriction. Request the signed
unit and transfer records in Box 153 and use the reading-room interview
to resolve the labels and dates against those records.

## Working coverage and next review

| Measure | Working data |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Original file reviewed, by active profile | 8 |
| Verified employment or self-employment | 783 |
| Verified affiliations | 1,959 |
| Requires archival review | 12,273 |
| Explicitly flagged as blocked by source access | 0 |
| Negative-protocol dispositions | 1,093 |
| Negative dispositions with one nonplanned log record | 727 |
| Known commissioned within that one-record group | 92 |

The employer-claim totals include internal decisions: **111** confirmed,
**1,109** high, **856** medium, **6** low and **6** conflicting. They
count claims, not unique people or public analytics results. Other
statuses and source counts are in the [coverage report](research_coverage.json).
The public site remains at [Batch 1264](release_batch_1264.md).

A single log may summarize several searches. The new read-only
`--single-attempt` filter selects cases for closer review and does
not change any research outcome. First-pass cases in Box 68 share an
archival location, while the commissioned cohort begins at Box 69.
For the next Box 68 review, a [Chemical & Engineering News notice](https://doi.org/10.1021/cen-v061n018.p046)
surfaced a Robert O. Boote lead. The publisher page could not be inspected
here. Treat it only as discovery and check a period commencement list
or alumni record before entering an affiliation.

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-access-resolutions_batch-1270_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay uses a writable copy of Batch 1269. Add `--commissioned`
for a focused review; all-personnel remains the default.

The evidence import replayed without duplicate attempts or claims.
The saved checkpoint passed integrity and foreign-key checks. Both
protected reference fields were absent from the new batch artifacts.
All **877** Python tests passed using the `unix-excl` VFS only for
temporary test databases, as documented for the prior batch. The
production database configuration and website build are unchanged.
