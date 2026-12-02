# Batch 1280: Box 541 occupations and Army chronology

All **19** one-log negative dispositions in Box 541 received a
documented recheck on December 1, 2026 (New York local date).
Five now have Army civilian categories, seven need identity review,
six require originals, and one needs temporal review. No named
employer, original-file inspection or entity merge was added.

## Civilian categories on five Army records

The [Army extract](https://catalog.archives.gov/id/1263923) was
verified against its pinned fingerprint (9,200,232 records).
Four nonshared numeric references and Mary Moskwa's exact name and
printed letter-prefixed reference matched. For Moskwa, only the
delimiter convention differs between the printed index and Army
file; no prefix or digit was inferred.

| Person | Recorded Army entry | Civilian category |
| --- | --- | --- |
| Robert K. Mosher | August 13, 1943 | [Civil engineer](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170) |
| Jerome Moskol | January 30, 1941 | [Salesperson](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Theodore Moskowitz | October 2, 1943 | [Lawyer or judge](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Mary Moskwa | May 15, 1943 | [Machine-shop or related work, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| George H. Moss | December 7, 1942 (Enlisted Reserve Corps) | [Student](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |

Moskol's card predates both COI and OSS. The other recordings do not
establish that the activities preceded each person's first OSS work.
The categories do not name an employer, a professional title, or a
school. The Army adds the middle initial J to Moskol and the suffix
Jr. to George H. Moss. Neither is substituted into the original index;
George W. Moss remains separate.

## Lt. Rudolf L. Mosler: a dated course, but no documented OSS transfer

The [Artillery OCS Heritage Society class roster](https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_7-21-2025_.pdf#page=47)
places Rudolf L. Mosler in Fort Sill class 35-42, July 30 to October 22,
1942. An independent [Camp Ritchie roster](https://www.theritchieboys.com/complete-roster/m-o-surnames)
corroborates the uncommon name without dating the Camp Ritchie posting.
The Army's February 22, 1942 same-name enlistment card is a qualified
lead: its civilian category is managers or officials, not elsewhere
classified, but it names no organization. The enlisted-to-officer
record still needs to be found. The July–October course began after
OSS was [formally established](https://www.archives.gov/research/military/ww2/oss/timeline);
its timing relative to Mosler's personal appointment is unproved.

## Unresolved identities and requests

Rea B. Moseley's Army candidate agrees on the name but differs by
one character in the protected field. That mismatch is not corrected.
Herbert G. Moselle has a same-name Army candidate, not an officer
reference match. James R. Moses and George W. Moss have six and
twelve same-initial Army entries, respectively, with no independent
bridge to the indexed officer. McClora Moses's rare name and a later
burial transcription help locate the Army candidate; the index's
alternate filing note still calls for checking original records.
The Army Wilson Mosley candidate lacks the index's H and did not
match its field. The [HQ finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
provides surname ranges, not inspected individual cards.

Request RG 226, Entry A1-224, Box 541, on printed pages
[331](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=331)
and [332](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=332).
Use **230/86/37/02** for Robert K. Mosher and **230/86/37/03** for the
other eighteen. The batch retains a specific archival question for
every profile.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 785 |
| Verified affiliation | 1,964 |
| Requires archival review | 12,345 |
| Negative-protocol dispositions | 940 |
| Negative dispositions with one nonplanned log | 574 |
| Known commissioned within that one-log group | 75 |

Apply to a writable Batch 1279 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box541-recheck_batch-1280_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Two imports produced only **19** additional attempts and **eight**
qualified claims. Printed values, link memberships and canonical
organization identities did not change. The SQLite integrity and
foreign-key checks and all **905** Python tests passed. Exact claim
confidence and status counts are in the [coverage report](research_coverage.json).
Inspection does not equal completion of the research protocol.
Next: Box 542, page 332, row 5 for all personnel, or row 15 when
starting with commissioned personnel. The site was not redeployed.
