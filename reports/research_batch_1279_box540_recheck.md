# Batch 1279: Box 540 occupations and original-file requests

All **17** one-log negative dispositions in Box 540 received a
documented recheck. **Nine** now have dated Army civilian categories,
**six** require originals, and **two** need identity review. No named
pre-OSS employer, original-file inspection, or entity merge was added.

## Two dated findings before formal OSS creation

An exact nonshared field and full-name comparison in the
[pinned Army file](https://catalog.archives.gov/id/1263923) supports
the two entries below. Both predate
[OSS's formal creation on June 13, 1942](https://www.archives.gov/research/military/ww2/oss/timeline).
COI already existed; the card dates the classification, not employment
tenure or the first intelligence assignment.

- **George Moschinsky**, October 17, 1941: the Army's transport
  group for chauffeurs and bus, taxi, truck, or tractor drivers.
  It does not select any one of those occupations or name a company.
  A [1965 art feature](https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1965-27.pdf#page=3)
  is not a bridge to this indexed person or earlier employer.
- **Charles E. Morse**, June 8, 1942 (Enlisted Reserve Corps):
  general office clerk, with no employer or job dates. The reserve
  layout was checked before reading the civilian field.

## Other wartime card categories

The cited manual pages were checked visually. The Army entries
below do not establish that their recorded civilian statuses
preceded each person's first OSS service.

| Person | Army entry | Civilian category |
| --- | --- | --- |
| Thomas T. Morrison | August 19, 1943 | Machine-shop or related work, not elsewhere classified |
| Edward F. Morrissey | May 17, 1943 | Tinsmith, coppersmith, or sheet-metal worker |
| Robert H. Morrissey | August 17, 1942 (reserve) | Student, school unknown |
| Charlie B. Morrow | January 27, 1944 | Surveyor |
| Lloyd J. Morrow | August 26, 1943 | Textile weaver |
| George P. Morse | March 29, 1945 | Public official, not elsewhere classified |
| Arlo G. Morton | July 16, 1943 | Repairer or mechanic, not elsewhere classified |

Ten exact eligible fields matched in **9,200,232** Army records.
The tenth, **John E. Morrone**, has a May 12, 1942 entry with a
miscellaneous category. That entry identifies neither a job nor
unemployment and did not yield a public occupation claim.
An [Oregon Army-program list](https://scholarsbank.uoregon.edu/server/api/core/bitstreams/c34eae0d-af46-40c6-92f9-a1ab69e7f0ee/content#page=25)
names John F. Morrissey, not Robert H. The
[CIA's 1949 appointment records](https://www.cia.gov/readingroom/docs/1949-05-02.pdf#page=41)
do not identify George P. Morse's 1945 civilian office.

## The officer cases and archive routing

**Derek G. Mortlock.** The [1940 Oranges directory](https://www.digifind-it.com/maplewood/data/city-directories/1940/1940_p8.pdf#page=46)
lists the distinctive name without an occupation. The pinned Army
file supplies a same-name May 3, 1941 entry, but no exact link to the
printed officer reference. The comparison-only leading-zero attempt
returned nothing. The British officer's [Gazette entry](https://www.thegazette.co.uk/London/issue/37867/supplement/547/data.pdf#page=1)
gives **Douglas Gerald**, not Derek. Compare the commissioned record
and filed reference before assigning the 1941 candidate.

**William D. Morrison** has sixteen same-initial Army name-band returns;
none identifies this Major. Request the signed officer papers and unit.
The **Guy Mortner** entry was visually confirmed; Mortimer and Mortnier
remain searches, not corrections. The
[HQ officer finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3)
places these surnames within Army officer roll 19 if the branch is
confirmed. No individual card was inspected.

Use RG 226, Entry A1-224, Box 540,
[printed page 331](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=331).
For **Dorothy V. Morton**, use location **230/86/37/02**; the other
sixteen cases use **230/86/37/03**. Preserve Chalen Mory's printed
spelling and the Caf grades for Billie J. Morrone and Dorothy V.
Morton. Every row has its own original-file question.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 785 |
| Verified affiliation | 1,964 |
| Requires archival review | 12,339 |
| Negative-protocol dispositions | 959 |
| Negative dispositions with one nonplanned log | 593 |
| Known commissioned within that one-log group | 79 |

Apply to a writable Batch 1278 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box540-recheck_batch-1279_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The [coverage report](research_coverage.json) gives exact claim
and status totals. An initial inspection, case recheck or archival
assessment does not by itself complete a person's research protocol.

Replay left **17** unique attempt logs and **nine** qualified claims.
No printed values, link memberships or organization records changed.
None of the twelve populated protected fields appeared in the batch
or report. SQLite integrity and foreign-key checks and all **902**
Python tests passed. Next is page 331, Box 541, row 28 for all personnel,
or row 33 for the commissioned selection. The site was not redeployed.
