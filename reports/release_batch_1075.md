# Batch 1075: page 165 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries on
page 165 have saved outcomes: 23 need identity review, 13 have occupations
without named employers, five require archival review, three have conflicting
sources, one has documented earlier employment, and one already had a
completed disposition. The release includes 44 first attempts and one
follow-up: 41 first attempts and the follow-up in the main review, plus
three first attempts in the [opening checkpoint](research_batch_1075_opening.md).

- The two Joseph A. Gengerelli entries remain separate. Contemporary UCLA
  catalogues and the [OSS Assessment Staff account](https://wellcomecollection.org/works/z9va5p3c)
  support the psychology appointments only for the linked entry. They do
  not date an immediate transition into OSS. Gerald L. Genaw's
  [1940–41 directory](https://stclaircountylibrary.org/content/download/3401/41491/version/1/file/PortHuronCityDirectory1940-1941_Part2Compressed.pdf),
  printed p. 109, lists him as a student without naming a school; his paper
  company employment is dated to 1946 and not counted as pre-OSS.
- The [May 1944 OSS memorandum](https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf)
  and [military memorial](https://soledadmemorial.org/plaques/first-lieutenant-charles-gennerich/)
  corroborate Charles J. Gennerich's wartime identity. They do not establish
  an immediate predecessor or a civilian employer. His potential British
  personnel file is an archival lead, not evidence already reviewed.
- Fourteen Army-entry occupation or student observations are qualified
  and do not identify a workplace or school. In particular, David R.
  Gentle's category covers attendants at filling stations **or** parking
  lots; it does not put him on the oil-company list. George A. George's
  follow-up does not replace the earlier probable identity or archival
  disposition. Roy L.'s indeterminate category supports no occupation.
- Ray Georges's protected identifier is shared with the separate Isisdoros
  Georgitsis entry on page 166. A roster contains a Raymond Georges wartime
  lead, but the occupation was not transferred between entries. Anthony
  Gemmo's conflicting match also receives no occupation from the Army record.

## Reproduction and coverage

`python3 -m scripts.generate_batch1075_page165_bundle` reproduces the main
review: 42 saved attempts, 18 claims, eight source registrations, 69
claim-source links and 17 Army decisions (15 identity acceptances and two
conflicts). Bundle SHA-256:
`3b0147d0094067a3519be6831d2ddf0a3db6cb5de6fb61903efe667c481157ab`.
The corrected bundle passed an idempotent disposable replay; the canonical
import passed SQLite integrity and foreign-key checks. No authenticated
NARA Catalog API access or on-site personnel-file review was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked printed rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,580 of 23,935 | 77.6269% |
| People with a verified affiliation | 1,302 of 23,935 | 5.4397% |
| People with a verified employer finding | 579 of 23,935 | 2.4191% |
| People assessed for archival follow-up | 17,438 of 23,935 | 72.8557% |

There are 5,355 not started, 1,262 in progress, 10,687 requiring archival
review and 33,957 saved attempts. There are 8,664 source registrations
across 4,920 distinct documents and 713 possible duplicate groups. Claim
confidence: 2,058 confirmed, 5,806 high, 3,560 medium, 288 low, 485
conflicting and two unresolved. The employer metric includes verified
self-employment. Archival assessment is not physical file examination.

## Validation and publication

- All 226 Python tests and the checks in the automated 200-profile audit
  passed. The audit does not infer gender from names.
- The public projection contains 23,935 profiles, 1,479 organizations,
  5,187 affiliations, 11,905 claims and 7,338 source registrations. Its
  67-asset manifest covers 148,893,047 bytes, SHA-256
  `cc24e6a6100b607505aebf6e57d34c34662ab460615dc66ab174fd5a434a164a`.
- The project-base-path build produced 25,471 HTML pages. All 23,935 static
  profiles matched the 26 directory shards. The 81 local browser tests
  passed, including 12 release and 30 accessibility checks. The link scan
  resolved all internal links and inventoried 52,808 external URLs; it
  did not check every external page live.
- The public privacy scan inspected 25,543 artifacts against 12,926
  protected values and 120 formatting variants; no unexpected match
  was found.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46240231902)
  succeeded from commit `b78dbdf57e5726ebeee6f80b54c603823e3ed688`.
  Independent live verification matched 67 assets, eight core routes,
  49 source-register pages and 44 first-review profiles. The
  [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  was verified separately. The [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46240232006)
  records the additional GitHub checks.
- [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/b78dbdf57e5726ebeee6f80b54c603823e3ed688/reports/research_coverage.md)
  is pinned to the public release. The [Batch 1076 opening checkpoint](research_batch_1076_opening.md)
  tracks three more profiles in the working database.
