# Batch 1157: first three new reviews on printed page 247

The [NARA index, printed page 247](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=247)
and the [Army WWII enlistment dataset](https://catalog.archives.gov/id/1263923)
agree on the initialized name and a distinct protected field for each
of these entries. The pinned Army source contains only one matching
given-name and surname for each. The historical
[occupation codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
defines the three categories. No one had a named employer identified in
this batch.

| Index name | Dated Army observation | Assessment and next step |
| --- | --- | --- |
| George N Keramas | 18 Feb 1943, kitchen work across several establishment types (code 2-29, image 172) | Medium temporal confidence: individual first OSS date unknown. Box 400 may give a workplace and establish sequence. Do not assume a restaurant. |
| Jean J Kerherve | 27 Feb 1942, chauffeur or bus, taxi, truck or tractor driver (7-36, image 174) | High: predates OSS formation. Check Box 401 for a workplace and dates; the type of driving is not known. |
| Hans T Kessler | 6 Feb 1942, actor (0-02, image 170) | High: predates OSS formation. No studio, troupe or production established; check Box 402. |

The dates are for the recorded observation, not the start or end of
employment. None is treated as the immediate predecessor or last
civilian job. The three outcomes and evidence are saved in the working
database and are **not** included in the page 246 public release.

Working counts: **23,978** printed rows linked to **23,933** active
profiles; **22,108 (92.3745%)** have a documented attempt;
**688 (2.8747%)** have a verified named employer;
**1,615 (6.7480%)** have a verified affiliation or occupation;
**20,849 (87.1140%)** have been assessed for archival follow-up,
including **11,555** marked for archival review. **1,825** await
a first attempt. Page 247 has **5 of 46** first reviews saved.
The 200-profile audit, SQLite integrity and foreign-key checks,
and 683 Python tests passed.

Resume from the private page 247 checkpoint. Run
`python3 -m oss_research --db PATH_TO_WORKING_SQLITE coverage-report`
to verify coverage, then work the 41 remaining page 247 rows in
Boxes 400–402. Preserve the dated occupation observations even if
later sources identify a different role or workplace.
