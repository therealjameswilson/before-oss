# Batch 1272: Revisit 13 Box 114 dispositions

All 13 single-log negative dispositions on printed page 74, Box 114,
received a second outcome. **Ten** now require original-file review
and **three** need identity review. No entity was merged, no original
personnel jacket was inspected, and no new employer, occupation,
education or transfer claim was published.

## Leads worth pulling

**Alfred F. Cavallo (row 30).** The nonshared exact name and field in
the [Army merged file](https://catalog.archives.gov/id/1263923)
confirm the record link, but the entry is **January 16, 1946**,
after [OSS termination](https://www.archives.gov/research/military/ww2/oss/timeline).
The [historical Army code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=8)
places the entry's residence code in Hartford County, Connecticut.
That is a search lead at the date of the later record, not a
pre-OSS address, occupation, or proof of first enlistment.
Compare the signed earlier work history with
[Connecticut State Library military records](https://libguides.ctstatelibrary.org/hg/militaryrecords/wwii).

**Marion S. Cave (row 36).** Helen L. Clagett's 1947
[legal guide](https://tile.loc.gov/storage-services/service/ll/llglrdppub/2019668534/2019668534.pdf#page=81),
printed p. 67 and note 70, credits a Marion Cave with translation and
editing for the Office of Inter-American Affairs. It identifies
the nine-page *Forest legislation in Ecuador* (1945) as the work
of Marion S. Cave, Research Division, Social and Geographic Section.
The rendered page and title page were checked. This is a specific
archival route, not a link to the similarly named OSS record or a
statement that OIAA was her immediate predecessor. Check the
mimeograph, OSS jacket and
[RG 229](https://www.archives.gov/research/guide-fed-records/groups/229.html),
sections 229.2 and 229.4.3. Do not import the Berkeley botanist's
career or later associations without an independent identity link.

**Irene E. Cebula (row 46).** The Smith class-year candidate still
lacks the indexed E. and a wartime bridge. The publicly listed
[Smith College Class Books](https://libraries.smith.edu/research-tools/smith-digital-collections/college-publications)
stop at 1933; that collection cannot resolve a 1945 class lead.
Ask for the 1945 enrollment name and a dated work or leave record
to compare with the signed OSS application. No school or employer
is attributed to the index profile.

## Box 114 request packet

RG 226, Entry A1-224, printed [index page 74](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=74),
archival location **230/86/28/05** for all 13 rows in this packet.
Protected service fields are withheld. The names and rank cells were checked
on the rendered page. Request each jacket separately:

| Row | Indexed name | Start with |
| --- | --- | --- |
| 30 | Alfred F Cavallo | Earlier signed enlistment or appointment and named pre-OSS employment; 1946 Connecticut lead only. |
| 31 | James D Cavanagh | Service field and initial posting. One agreeing Army name-only lead is a November 1942 reserve entry without a matching reference. |
| 32 | John E Cavanagh Jr. | Commission, signed reference and orders. The indexed grade is Capt; the [1947 Army register](https://archive.org/details/officialarmyregi1947unit) search found other Cavanagh entries, not an accepted match. |
| 33 | Denbnis V Cavanaugh | Signed given name and branch. Literal Denbnis and variant Dennis checks did not identify the indexed person. |
| 34 | Florence L Cavanaugh | Signed full name, grade or status, earlier employer and appointment date. |
| 35 | Bennett M Cave | Given and middle names, not a transposed surname; original work history. |
| 36 | Marion S Cave | Dates and reference linking the OSS jacket to the OIAA section or disproving the candidate. |
| 37 | Margaret M Caven | Signed name variants, first role and work history. |
| 38 | Richard C Cavendish | Original short-reference form, branch and nationality; do not construct a full number. |
| 39 | Doris Caverly | Middle name if recorded, locality and earlier occupation. |
| 41 | Katehrine N Cawthon | Signed spelling and employment or service chronology; Katherine and Catherine are search variants only. |
| 42 | Norman N Cawthon | Full name, branch and first assignment. The [Field Artillery OCS list](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_master_alpha_list__1941-73__updated_8-5-2025a.pdf#page=148) names different people, including the separate Stanmore row. |
| 46 | Irene E Cebula | Full signed enrollment name and wartime assignment to test the Smith candidate. |

HQ cards in [UD-WX1567](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf)
are secondary, conditional routing: roll 3 for the enlisted name
range and roll 16 for the Army officer range. These finding-aid
ranges do not establish service or inclusion.

## Coverage and continuation

The pinned Army scan covered **9,200,232** records. It returned
one exact field match (post-OSS), one exact miss, and two empty
one-zero machine comparisons. Variant and name-prefix counts
are not counts of identified people.

| Measure | Working checkpoint |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented first inspection | 23,933 / 23,933 |
| Active profiles with an archival assessment | 23,933 / 23,933 |
| Active profiles with a logged original file review | 8 |
| Verified employment or self-employment | 783 |
| Verified affiliation | 1,959 |
| Requires archival review | 12,290 |
| Negative-protocol dispositions | 1,072 |
| Negative dispositions with one nonplanned log | 706 |
| Known commissioned within that one-log group | 90 |

Employer and affiliation claim totals did not change. Full counts
are in the [coverage report](research_coverage.json). The live
site remains at [Batch 1264](release_batch_1264.md).

Apply the reviewed outcome bundle to a writable copy of Batch 1271:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box114-recheck_batch-1272_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The filter prioritizes sparse logs for review; a single log may
document several searches and isn't evidence of a failed protocol.
The next all-personnel selection starts at page 75, rows 1 and 4,
also in Box 114, followed by Box 115. The focused commissioned
selection starts at page 322, Box 527.

Replay produced exactly **13** unique new attempts. The saved
checkpoint passed SQLite integrity and foreign-key checks; none of
the five populated protected references appeared in the new
artifacts. All **881** Python tests passed. This batch was not
built or deployed to the public site.
