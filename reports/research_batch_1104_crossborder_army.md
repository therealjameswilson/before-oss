# Batch 1104 — cross-border records and Army comparisons

This checkpoint adds 16 saved first reviews: 15 on index page 194 and
one cross-reference on page 204. The evidence records an earlier named
employer for two people, separate cross-border and civic affiliations,
and ten Army records reporting an occupation or student status. It does
not close Batch 1104 or update the live site.

## Named employers and affiliations

- **Ulysses Severin Harkson**, page 194, Box 314. The [March 26, 1927
  *Ashland Daily Tidings*, page 1](https://oregonnews.uoregon.edu/lccn/sn96088003/1927-03-26/ed-1/seq-1.pdf)
  identifies him as manager of a Henningsen Produce Company branch. The
  [Tax Court findings](https://www.casemine.com/judgement/us/5c25f41e342cca13166a85cf)
  and [published appeal](https://law.justia.com/cases/federal/appellate-courts/F2/243/954/6661/)
  document his later presidency. A [1926 U.S. patent](https://patentimages.storage.googleapis.com/6f/1b/9a/3e5041ce249d2f/US1595778.pdf)
  corroborates his distinctive full name and work in food processing.
  Brazil’s [1941 decree 8.371](https://legis.senado.gov.br/norma/413944/publicacao/15766491)
  documents a separate corporate affiliation. It does not establish that
  the Brazilian firm employed him or directly preceded his OSS service.
- **Robert A. Henningsen**, indexed as R.A. Henningsen on page 204, Box
  328. The Tax Court names both forms and documents paid Henningsen
  Produce Company work in Shanghai from October 1929 to November 1941.
  It separately documents his assignment to establish an egg-drying
  plant for Cia. U.S. Harkson do Brasil in 1942, followed by OSS entry in
  February 1943. The Brazilian assignment is a qualified likely
  immediate predecessor; the record does not establish a direct
  transfer or which company paid him there. The two court opinions
  arise from the same proceedings and are not independent proof.
- **Moon Duck Harr**, page 194, Box 314. A [1942 election record in the
  Independence Hall of Korea archive](https://search.i815.or.kr/contents/daehanin/daehaninDetail.do?daehaninId=2-K03560-000)
  places his elected Korean National Association secretary role in New
  York. The Chicago records are separate, and the [Korean ministry’s
  account](https://e-gonghun.mpva.go.kr/user/ContribuReportDetail.do?goTocode=20001&mngNo=955719&pageTitle=Report)
  connects the name to OSS service in 1945. Neither civic role is
  counted as paid employment. An inconsistent postal-work lead remains
  in private review.

## Army comparison

The official bulk extract comparison scanned 9,200,232 entries and
tested 16 eligible fields on the index page. Thirteen precheckpointed
candidates received individual decisions: ten accepted, one probable,
and two rejected. The ten accepted records document eight occupational
categories and two instances of student status without a named school.
None is used as evidence of an employer or immediate OSS predecessor.
Three fields without a hit do not by themselves establish an outcome.

The Harry/Harold Harlow discrepancy remains a possible match, not an
attributed occupation. The conflicting name on a shared Harrington
field is not evidence for the second Simon C. Harrington filing. The
warehouse category belongs only to the first Simon C. Harrington
filing. All Harrington filings remain separate.

## Working coverage

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Indexed rows preserved and linked | 23,978 / 23,978 | 100.0000% |
| People with at least one saved attempt | 19,867 / 23,934 | 83.0074% |
| People with verified named employer evidence | 615 / 23,934 | 2.5696% |
| People with verified affiliation evidence | 1,392 / 23,934 | 5.8160% |
| People assessed for archival follow-up | 18,666 / 23,934 | 77.9895% |

The 35,251 saved attempts leave 4,067 people without a first attempt.
The database has 714 possible duplicate groups, 618 conflict signals,
and 9,362 source registrations covering 5,391 distinct documents. All
claim types combined: 2,075 confirmed, 5,963 high, 3,937 medium, 367
low, 504 conflicting, and five unresolved.

| Research status | People |
| --- | ---: |
| Verified employer found | 511 |
| Documented earlier employer found | 342 |
| Occupation only found | 2,800 |
| Completed | 333 |
| No reliable result after protocol | 1,156 |
| Requires archival review | 10,960 |
| Blocked by source access | 2 |
| Candidate found | 331 |
| Needs identity review | 1,537 |
| Needs temporal review | 98 |
| Conflicting sources | 538 |
| In progress | 1,259 |
| Not started | 4,067 |

The status counts are mutually exclusive; the employer coverage count
instead follows the qualifying claims, regardless of queue status.
An archival assessment does not mean a physical file was examined.

## Reproduction and checks

- Both reviewed bundles and the candidate decisions replayed
  idempotently. All printed index values and parser fields match the
  pre-batch database; only two mutable identity review fields changed on
  13 source records. SQLite integrity and foreign-key checks passed.
- All 428 Python tests passed. An isolated public export passed
  redaction checks and confirmed Harkson has no immediate attribution,
  Henningsen's single immediate affiliation is qualified, and Harr's
  unverified lead is withheld. No production deployment was made.
- Cross-border evidence SHA-256:
  `74dd6ae4b8d4a8a496b768e66ea748e4a0c1ae9f99153d93d7b9195d6ccecb67`.
  Army evidence SHA-256:
  `04dc38ba20b8b19b64a5ae2ce913c0e39b68bd9d32f92b99f93ff04a25712f46`.
- Private continuation in the active checkout:
  `research/backups/batch1104-page194-crossborder-army.sqlite`.
  No live authenticated Catalog call was made.

Resume with the 28 page 194 filings still awaiting first review, and
follow up the separately flagged case already in progress. At this
checkpoint, 18 of the 46 printed filings on that page have a saved
attempt. The current public release remains
[Batch 1103](https://github.com/therealjameswilson/before-oss/actions/runs/46300638940).
