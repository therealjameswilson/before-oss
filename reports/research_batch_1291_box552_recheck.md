# Batch 1291: Box 552 and Natirbov's General Foods employment

Rechecked all **16** Box 552 negative dispositions with one
nonplanned log. One now has a verified immediate employer,
eight have qualified civilian categories, three need identity
review, and four require original-file research.

## General Foods to OSS

[The Washington Post obituary](https://www.washingtonpost.com/archive/local/2002/02/05/obituaries/ade9aafb-610f-458c-b73a-6f9b97d2a3a8/)
reports that **Malia Guirey Natirbov** was an **advertising executive at
General Foods before joining OSS**. The rare full initialized name
agrees with the index's only Natirbov filing, and the obituary names
OSS directly. The [previously reviewed State Department guide](https://www.governmentattic.org/3docs/35StateDeptSSGuides_2000-2006.pdf#page=601)
independently gives the variant *Malia Giurey Natirbov* and
corroborates the wartime liaison and translator context. It is not a
second employer source.

The source wording **General Foods Inc.** is preserved alongside
the historically documented corporate name **General Foods
Corporation**, supported by a [1940 Purdue archival item](https://archives.lib.purdue.edu/repositories/2/archival_objects/54395).
The obituary explicitly states the employment-to-OSS sequence. It
does not date the job, identify a division, or establish his last
civilian employer before a separate military assignment. The
original personnel file remains the follow-up for those details.

The obituary also reports a **1935 Georgetown University degree**.
This remains a qualified student affiliation, not employment. The
[1935 commencement-program finding aid](https://findingaids.library.georgetown.edu/repositories/12/archival_objects/1348909)
identifies where to check the degree; the individual program entry
was not inspected.

## Eight Army categories, not workplaces

| Person | Army card date | Civilian classification |
| --- | --- | --- |
| Richard Natali | September 17, 1942 | [Transportation work, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| Arthur R. Natho | June 23, 1943 | [Manager or official, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171) |
| Anthony E. Natoli | September 28, 1942 | [Textile manufacturing work, not elsewhere classified](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173) |
| Lambro J. Naumoff | July 3, 1943 | Foundry work, not elsewhere classified |
| Santos C. Navarro | April 24, 1944 | [General farmhand](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=172) |
| Walter T. Nawrocki | October 13, 1942 | Electrical machinery or accessory manufacturing, not elsewhere classified |
| Glenn R. Naylor | January 18, 1944 | [Student, school unnamed](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |
| Herman E. Naylor Jr. | April 17, 1943 | General office clerk |

All eight card dates postdate formal OSS creation. They do not
place the work or study relative to each person's first OSS
assignment. For Herman E. Naylor Jr., the Army given-name
field reads *HE MAN*. The nonshared protected reference, surname,
middle initial, and suffix support the comparison; the damaged
given name is not published as an alias or substituted for
the printed index name.

## Identity and archival routing

The [Army Register](https://archive.org/details/officialarmyregi1945unit)
did not provide a corroborated original-reference match for
Jean M. Nater, Jack R. Naylor, or John Nazzarro. A relative's
obituary does not independently resolve Josephine Naymark or
establish her employer. The index notation **NO CO** for Irwin
M. Nathanson remains uninterpreted.

Request Entry A1-224, Box 552, location **230/86/37/04**,
[printed page 338](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=338).
No original personnel file was newly reviewed.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,984 (8.2898%) |
| Requires archival review | 12,428 |
| Negative-protocol dispositions | 712 |
| Negative dispositions with one nonplanned log | 346 |
| Known commissioned within the one-log group | 42 |

Source inspection does not certify completion of the full research
protocol. The [coverage report](research_coverage.json) gives all
claim and status counts. The next all-personnel result in page
order is the out-of-sequence Box 565 filing on page 338, row 18.
The next commissioned result is Box 553, page 338, row 37.

Apply to a writable Batch 1290 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box552-recheck_batch-1291_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **16** unique review logs and **10** claims
(one high and nine qualified medium). All **939** Python tests
passed. SQLite integrity, foreign keys, printed data, source links,
canonical organizations and scans for **11** protected fields
passed. The website was not redeployed.
