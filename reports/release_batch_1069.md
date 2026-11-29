# Batch 1069: page 159 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 index entries on
page 159 remain separate and have saved dispositions: 25 identity reviews,
10 archival reviews, six occupation-only results, three temporal reviews,
one documented earlier employer, and one identity conflict. The batch
records 42 first attempts and retains four independently reviewed
profiles without overwriting their evidence.

- A [wartime personnel board](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  records Peter Gaitz's earlier civilian engineering and leadership of the
  Yugoslav government's Map Division. He joined OSS as a civilian in
  May 1943 and entered the U.S. Army on July 5. The Army entry corroborates
  that date; neither the later Army post nor the undated end of the
  civilian office is marked as his immediate pre-OSS role.
- [Bryant University's collection](https://digitalcommons.bryant.edu/gaillaguet_war/)
  documents Raymond L. Gaillaguet's 1941 accounting education and holds his
  wartime OSS correspondence. Bryant College is recorded as student
  affiliation, not a job. The biography's named accounting firm has no
  dates and is withheld from the public profile. Raymond Gaillarde stays
  separate.
- Two military archives substantiate Stephen Galembush's wartime identity,
  without providing a prior employer. The
  [Gale and Fussler opening checkpoint](research_batch_1069_opening.md)
  separately documents Esson M. Gale's earlier academic and government
  roles and keeps Herman H. Fussler's affiliation qualified.
- The scan covered 9,200,232 Army rows and found 14 identity candidates
  for 17 eligible entries. Twelve matches were accepted, with nine
  publishable occupation or student observations. An accepted 1946
  entry, an indeterminate code 999, and Gaitz's post-OSS induction code
  do not establish additional earlier work. The Willam/William variant
  is unconfirmed and a different name at Frederick Gagne's identifier
  was recorded as a conflict without borrowing any occupation.
- The first-attempt cohort used individually logged exact-name OSS and
  occupational discovery, a separate official-domain search and targeted
  verification of promising sources. No authenticated NARA API queries
  were used. These saved outcomes include cases requiring more research
  and are not evidence of a lack of employment.

## Reproduction and coverage

`python3 -m scripts.generate_batch1069_page159_bundle` recreates the
review: 42 attempts and updates, 11 affiliations, 14 claims (two
withheld), 10 source registrations, two new organizations, and 47
claim-source links.
SHA-256: `d22c105869b0a1b5da28a986374e5ca072316f63c2ef7403fbf74f21e243b137`.
Two disposable replays and the canonical import passed integrity and
foreign-key checks. The Army review CSV saves 14 candidate decisions.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,309 of 23,935 | 76.4947% |
| People with a verified affiliation | 1,286 of 23,935 | 5.3729% |
| People with a verified employer | 591 of 23,935 | 2.4692% |
| People assessed for archival follow-up | 17,182 of 23,935 | 71.7861% |

There are 5,626 not started, 1,262 in progress, 10,629 requiring archival
review, 33,685 attempt records and 8,571 citations across 4,857 distinct
sources. The claim store contains 2,055 confirmed, 5,775 high, 3,499 medium,
287 low, 480 conflicting and two unresolved records. Assessment is not
physical examination of the files.

## Build and validation

- All 195 Python tests and seven gates in the automated 200-profile
  audit passed. The sample does not infer gender from names.
- The public projection has 23,935 profiles, 1,464 organizations,
  5,099 affiliations, 7,245 source records and 11,805 claims. All 67
  assets (147,582,539 bytes) matched the local manifest, SHA-256
  `3760e13a3aee182ee723828f41226badb4430e562f937f17dfa57918291ae3dc`.
  All 23,935 profile records matched the 26 public shards.
- The static build produced 25,456 HTML files. All 81 bounded browser
  checks, including 12 specific to this batch and 30 accessibility
  checks, passed. Internal links resolved; 52,746 external URLs were
  inventoried, not exhaustively checked live.
- The privacy check scanned 25,528 public artifacts against 12,926
  normalized protected identifiers and 120 format variants. It found
  zero unexpected matches.

## Publication

- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46231999818)
  succeeded from commit `bc52f90d1b1ca20a2f551d749c0636c5b303156b`.
  Independent live verification matched 67 assets, eight core routes,
  49 source-register pages and all 44 changed profiles. The live
  [oil-company directory](https://therealjameswilson.github.io/before-oss/oil-companies/)
  shows 15 people across 16 companies.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46231999851)
  passed, including build, browser and accessibility tests and the public
  identifier audit.
- [Exact deployed status counts](https://github.com/therealjameswilson/before-oss/blob/bc52f90d1b1ca20a2f551d749c0636c5b303156b/reports/research_coverage.md)
  are pinned to the release. Working totals advance separately in the
  [Batch 1070 opening checkpoint](research_batch_1070_opening.md).
