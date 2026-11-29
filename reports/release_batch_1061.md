# Batch 1061 release audit

Research and release preparation date: 2026-11-28 America/New_York.

## Release contents

- NARA index page 316, rows 1-46: Paul Mellon through Ladislaus S.
  Merecicki. The official 522-page PDF matched the frozen provenance hash,
  and page 316 was rendered and visually checked. All 46 printed rows remain
  separately recoverable through 46 cautious active person entities.
- The rendered page preserves the printed spellings Sir Stewart Menzles and
  Majorie Q. Mercier. Searchable variants and prior research leads remain
  separate from the immutable indexed forms.
- Every person in the cohort has a saved terminal outcome: 17
  `requires_archival_review`, 12 `occupation_only_found`, nine
  `needs_identity_review`, four `conflicting_sources`, two
  `verified_employer_found`, and two
  `documented_prewar_employer_found`.
- Twelve accepted, nonshared, wartime-dated Army identity links support
  qualified occupational categories: bookkeeper or cashier, except bank
  cashier; paymaster, payroll clerk, or timekeeper; motor-vehicle mechanic or
  repairman; mechanical engineer; social or welfare worker; chauffeur or bus,
  taxi, truck, or tractor driver; general office clerk; waiter outside a
  private family; statistical clerk or compiler; photographer; general office
  clerk; and musician or teacher of music. None identifies a named employer
  or proves an Army-to-OSS sequence.
  The relevant official code-list pages 170-175 were rendered and visually
  checked before publication.
- Paul Mellon retains his verified employer and affiliation evidence; Amos W.
  Melton retains his verified employer outcome; Arthur Menken and Guillermo
  Mercader retain documented prewar affiliations; Joseph A. Mendenhall retains
  his high-confidence Army Air Forces pathway and Harvard student status; and
  Sir Stewart Menzles/Menzies retains the spelling bridge and SIS government
  assignment.
- Probable identities, common-name candidates, and conflicting records remain
  explicitly bounded. No occupation, employer, or biography was transferred
  across an unresolved identity boundary.
- Exact-name official, institutional, obituary, archival, employment,
  occupation, newspaper, directory, CIA-domain, and OSS searches were recorded
  as applicable. Search snippets, people-finder pages, genealogy, relatives,
  and chronologically irrelevant namesakes were not used as final evidence.
  No authenticated NARA Catalog API request was made.

## Evidence and import

- Reviewed evidence bundle: four sources, no new organizations, 12 qualified
  affiliations, 12 medium-confidence occupation claims, 46 person updates,
  and 46 research attempts. Existing reviewed employer, pathway, identity,
  duplicate, and conflict claims were preserved without duplication.
- The evidence import was tested twice against a disposable database and was
  idempotent: both imports reported the same 12 affiliations, 12 claims, 48
  claim-source links, four sources, 46 person updates, and 46 attempts.
- Evidence-bundle SHA-256:
  `9508e850ef30eac631ddfddc7a74297d6baec24571bc2b91da632451d816fa5a`.
- After import, export, coverage, and profile-audit runs, the release database
  has SHA-256
  `9d4f0a369bc2f31fba2ade83dfc900a69ac2f74739ea06d25974e944c1465ba5`.
- SQLite integrity is `ok`, foreign-key violations are zero, page 316 contains
  46 linked source rows and 46 people, and all 46 people have terminal
  outcomes.

## Coverage prepared for publication

- Index: 23,978/23,978 source rows linked (100.0000%).
- Research attempted: 17,989/23,935 active people (75.1577%). The count is
  unchanged because the cohort already had saved nonplanned attempts.
- Verified affiliation: 1,261/23,935 people (5.2684%).
- Verified employer: 578/23,935 people (2.4149%).
- Archival disposition assessed: 16,871/23,935 people (70.4867%).
- Not started: 5,946 people; in progress: 1,291 people.
- Research outcomes include 2,386 `occupation_only_found`, 10,492
  `requires_archival_review`, 489 `verified_employer_found`, 309
  `documented_prewar_employer_found`, 649 `needs_identity_review`, 53
  `needs_temporal_review`, 501 `conflicting_sources`, and 330 `completed`
  people.
- Claim confidence: 2,050 confirmed; 5,731 high; 3,403 medium; 263 low; 480
  conflicting; and two unresolved.
- Public projection: 23,935 profiles, 4,960 affiliations, 1,440 organizations,
  7,087 sources, and 11,660 published, qualified, or conflict claims.
- Citations: 8,382 across 4,715 unique source documents.
- Possible duplicate groups: 712. Total conflict flags: 584.
- Private derived data contain 4,987 affiliations, 1,454 organizations,
  33,316 research attempts, 20,417 unresolved rows, and 23,488 NARA pull-list
  rows.

## Local publication verification

- Focused Batch 1061 Python checks passed: seven tests. The complete Python
  suite passed: 485 tests and 89 subtests.
- Astro and TypeScript validation reported zero errors, warnings, or hints in
  a fully materialized disposable checkout.
- Static build: 25,431 pages. The public-asset copy contains 70 files totaling
  148,179,746 bytes.
- Bounded browser release suite: 90/90 checks passed across desktop, phone, and
  tablet: 21 Batch 1061 checks, 33 core-route and interaction checks, six
  analysis checks, and 30 accessibility scans with no serious or critical axe
  violations.
- Internal links: 25,431 HTML files checked; all links resolve. The checker
  inventoried 52,631 unique external URLs separately.
- Checked-in public manifest: SHA-256
  `f979315e76c34362aa68bc9d0b8390c9731eae4330a890bbf7c9129484a43424`.
  Local manifest verification matched all 67 canonical assets totaling
  145,832,575 bytes.
- Public-identifier audit: 25,503 output artifacts checked against 12,926
  normalized private identifiers and 120 formatted variants. It inspected
  1,590 candidate substrings and found zero aggregate, manifest-size, or
  unexpected boundary matches.
- The deterministic 200-profile stratified audit passed all seven defined
  gates.

## Deployment status

- Research commit `718956d03c83e0ca979a2bd01cf370c204e88e05` and the
  source-audit-safe test correction
  `5883e56f54d542f7ec2ed32ef9984642336d24dd` were pushed to `origin/main`.
- GitHub Test run
  <https://github.com/therealjameswilson/before-oss/actions/runs/46220231618>
  completed successfully in 5m26s. Its clean runner passed the core research
  tests, checked-in public-manifest verification, bounded browser release
  suite, private-identifier audit-source rebuild, all 328 historical-batch
  tests, and the public-identifier redaction audit.
- GitHub Pages run
  <https://github.com/therealjameswilson/before-oss/actions/runs/46220231610>
  completed successfully: the build job finished in 1m38s and the deploy job
  in 24s.
- Independent read-only verification of the repaired deployed commit matched
  the checked-in manifest byte for byte (SHA-256
  `f979315e76c34362aa68bc9d0b8390c9731eae4330a890bbf7c9129484a43424`),
  then verified all 67 canonical manifested assets (145,832,575 bytes), eight
  core routes, all 48 source-register pages, and all 46 Batch 1061 direct
  profile URLs.

Public base URL: <https://therealjameswilson.github.io/before-oss/>.

Full-index historical research remains unfinished.
