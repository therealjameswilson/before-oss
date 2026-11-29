# Batch 1070: page 160 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed index entries
on page 160 are preserved across 45 profiles. The two William J. Galione
rows were previously linked and received one research attempt. The page
has 22 identity-review, 14 archival-review, six occupation-only, two
documented earlier employer and one conflicting-source dispositions.
The new release adds 43 first attempts on the page and the two first
attempts in the [Galleani and Gilleani checkpoint](research_batch_1070_opening.md),
one of which is on page 169. Walter Galenson's existing evidence was not
changed.

- The [OSS Personnel Board, item CXXVII](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  documents Joseph Gallo's work as a waiter and Army entry in October
  1941 before OSS recruitment. The board and Army data independently
  match the indexed name and protected identifier. The Army entry also
  corroborates the date. The Board did not name a civilian employer,
  prior Army unit or exact transition date. The Army civilian code was
  broader and is not reported as a separate job. The Army relationship
  is not counted as civilian employment.
- Humberto Galleani edited the New York newspaper *La Stampa Libera*
  by October 1936. A separate wartime record documents an unnamed New York
  newspaper job before his Army entry; its employer is still unknown.
  No affiliation is assigned to the Gilleani filing.
- Nineteen Army candidates received saved decisions: 13 accepted, five
  plausible and one conflicting. Eight matched, dated Army entries
  support qualified occupation or student observations. Two code-999
  entries do not establish work or unemployment. The Gallagin and
  Galligan filings share a protected identifier, but no occupation was
  assigned to either. The Gallech and Galleck Jr. filings also remain
  separate without an assigned occupation. Fay K. Gallagher appears in
  two boxes and remains two separately assessed profiles.
- The sources reviewed included the original index, separately logged
  exact-name occupational and official-domain discovery, and follow-up
  document checks. No authenticated NARA Catalog API queries were used.
  A saved disposition is not necessarily completed historical research.

## Reproduction and coverage

`python3 -m scripts.generate_batch1070_page160_bundle` recreates the page
review: 43 attempts and updates, 10 affiliations, 10 claims, five source
registrations, one reused Army organization, 37 claim-source links, and
19 Army candidate decisions. Bundle SHA-256:
`de9835909194ffd810d64cb3a43e584b7790d6afe554f50429758e45516fcc02`.
Two disposable replays and the canonical import passed integrity and
foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,354 of 23,935 | 76.6827% |
| People with a verified affiliation | 1,288 of 23,935 | 5.3812% |
| People with a verified employer | 592 of 23,935 | 2.4734% |
| People assessed for archival follow-up | 17,219 of 23,935 | 71.9407% |

There are 5,581 not started, 1,262 in progress, and 10,643 requiring
archival review. There are 33,730 attempt records and 8,583 citations
across 4,863 distinct sources. Claim confidence: 2,058 confirmed,
5,777 high, 3,507 medium, 288 low, 480 conflicting and two unresolved.
Archival assessment is not physical personnel-file review.

## Build and validation

- All 200 Python tests and seven automated gates in the 200-profile
  audit passed. The audit does not infer gender from names.
- The public projection has 23,935 profiles, 1,465 organizations,
  5,112 published or qualified affiliations, 7,257 source records and
  11,818 claims. All 67 release assets (147,719,481 bytes) match the
  local manifest, SHA-256
  `b226def3340791bfd421a9ce040fb186c30be234f0c4bc11311821c507b64537`.
- The static build produced 25,457 HTML files. All 81 browser checks
  passed, including 12 release-specific and 30 accessibility checks.
  All internal links resolved; 52,751 external URLs were inventoried,
  not exhaustively checked live.
- The public-artifact audit scanned 25,529 files against 12,926 protected
  identifiers and 120 format variants. It found zero unexpected matches.

## Publication

Live deployment verification will be recorded here after release.
