# Batch 1283: Box 544 occupation evidence and identity review

This batch rechecked all **20** Box 544 negative dispositions with
one nonplanned research log. Seven now have qualified civilian
categories; eight require identity review and five require original
records. No named employer, school, personnel-jacket inspection or
entity merge was added.

## Seven exact, nonshared Army matches

The [Army extract](https://catalog.archives.gov/id/1263923) was
verified against its pinned fingerprint (**9,200,232** records).
Six eligible numeric references matched. **Johanna B. Mueller**
matched independently by name and her letter-prefixed reference
as printed, with only the cross-source delimiter normalized. The
seven occupations below are recorded categories, not legal names
of employers, proof of specific duties, or confirmation of a first
OSS posting.

| Person | Army recording date | Civilian category |
| --- | --- | --- |
| Frank F. Mucciolo | October 19, 1942 | [Retail manager](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Gordon M. Muchow | December 12, 1942 (Enlisted Reserve Corps) | [Chemist, assayer or metallurgist](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=170) |
| Nick Mudrick | June 28, 1941 | [Chauffeur or bus, taxi, truck or tractor driver](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| Arnold W. Mueller | December 10, 1942 | [Nursery operator or flower grower](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172) |
| Charles K. Mueller | February 6, 1942 | [Financial-institution clerk, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Johanna B. Mueller | February 25, 1943 | [Teacher or instructor, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| John P. Muench | January 18, 1944 | [Student](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |

Mudrick's recording predates COI and OSS. Charles K. Mueller's
recording predates formal OSS creation but not COI. The other
entries do not establish timing relative to each person's first
OSS duties. Mudrick's other same-name Army entry was not joined to
this profile, and the separate Rudolph Mudrick conflict was not
changed. Muchow's [1953 Monsanto notice](https://pubs.acs.org/doi/pdf/10.1021/cen-v031n038.p3909#page=5)
was checked and not backdated to wartime. Johanna Mueller's manual
category does not identify a school or distinguish kinds of instruction.

## Commissioned and archival cases

- **Edmund A. Mroz:** one same-initial Army record from January 1942,
  with no documented enlisted-to-officer bridge. It supplies a
  candidate, not an occupation for the listed captain.
- **Charles A. Mueke:** the [1934 Irvington directory](https://www.digifind-it.com/maplewood/data/city-directories/1934/1934_p13.pdf#page=39)
  gives Charles Muecke without the middle initial or a wartime link.
  The original OSS row clearly spells Mueke.
- **Gustave A. Mueller:** no match in a comparison-only lookup of the
  shortened officer field. The same-initial Army lead is not assigned.
- **William M. Mueller:** three same-initial Army leads and no
  individual bridge to the indexed captain. William A., William L.
  and William M. stay separate.

The [HQ finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
gives service-specific surname ranges, not individual file proof.
Request RG 226, Entry A1-224,
[page 333](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=333),
Box 544, location **230/86/37/03**. For **Elizabeth Mueller**, use
**230/86/37/02**. The Navy abbreviation and unexplained index note for
Edward J. Mroziz are not treated as an adjudication or a civilian job.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 789 |
| Verified affiliation | 1,970 |
| Requires archival review | 12,368 |
| Negative-protocol dispositions | 884 |
| Negative dispositions with one nonplanned log | 518 |
| Known commissioned within the one-log group | 65 |

Apply to a writable Batch 1282 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box544-recheck_batch-1283_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Repeat imports added only **20** unique attempt logs and **seven**
medium-confidence, qualified claims. All **915** Python tests,
SQLite integrity and foreign keys passed. Printed fields,
person-to-row memberships and the organization table were
unchanged. The [coverage report](research_coverage.json) gives exact
claim confidence and status counts. Next: Box 545, page 333,
row 31 for all personnel or row 33 for commissioned personnel.
This batch was not deployed to the public site.
