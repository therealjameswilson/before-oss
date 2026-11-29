# Batch 1083: page 173 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows
remain separately represented and have saved outcomes. This batch adds
45 first reviews, including 12 in the [opening checkpoint](research_batch_1083_opening.md).
Arthur J. Goldberg's existing review is unchanged. A saved outcome does
not establish employment or complete a person's prehistory.

- The [Smithsonian's Irving Goldman papers](https://sirismm.si.edu/EADpdfs/NAA.2003-11.pdf)
  document his 1942–43 research analyst assignment and reassignment from
  the Coordinator of Inter-American Affairs to OSS. Graduate study at
  Columbia is separate from employment. The same-name Irving **Goldberg**
  has a different index filing; the LBJ Library interview for the federal
  judge does not establish that filing's identity.
- Richard Franko Goldman's Goldman Band conductorship is a documented
  professional appointment, not a confirmed employment contract.
  The Yale graduate record and [contemporary *Time* item](https://time.com/archive/6662941/milestones-jun-24-1929/)
  document earlier magazine work for Laird Shields Goldsborough,
  without establishing his immediate OSS predecessor or his last
  civilian employer before service.
- Seven further Army comparisons support qualified dated occupational
  categories, such as acting, sales-clerk work and chemical-products
  production, with no workplaces inferred. Isadore Goldberg's protected
  match has a damaged surname; no occupational code was published for it.
- The [Smithsonian's Joseph Goldberger record](https://www.si.edu/object/joseph-goldberger%3Anmah_1297154)
  rules out the Public Health Service surgeon, who died in 1929. Melvin
  L. Goldburg's trade-almanac leads were not accessible and no film
  employer is attributed. Leonore Goldheir, David Goldknopp, Filmore C.
  Goldstein and Mabel S. Goldsten retain the letters printed in the index.

Page dispositions: 17 `needs_identity_review`, 16 `occupation_only_found`,
11 `requires_archival_review`, one `documented_prewar_employer_found`,
and one `verified_employer_found`. Review dispositions are not all
terminal biographies.

## Reproduction and coverage

`python3 -m scripts.generate_batch1083_page173_bundle` reproduces the
33 closing first reviews, seven affiliations, seven claims, 28 claim-source
links, four source registrations and eight Army decisions (seven accepted,
one plausible). Two imports into a disposable copy left 33 closing attempts
and eight decisions, without duplicates. Bundle SHA-256:
`9edab61f6a66168d37df166ab6360959746a783f7564498215d8bddafb9ff2b8`.
SQLite passed integrity and foreign-key checks. No authenticated Catalog
request or physical personnel-file examination was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,939 of 23,935 | 79.1268% |
| People with a verified affiliation | 1,330 of 23,935 | 5.5567% |
| People with a verified employer or self-employment finding | 589 of 23,935 | 2.4608% |
| People assessed for archival follow-up | 17,783 of 23,935 | 74.2971% |

There are 4,996 unstarted profiles, 1,260 in progress, 10,728 marked as
requiring archival review, 34,319 logged attempts, 8,838 citation
registrations and 5,038 distinct source documents. There are 713 possible
duplicate groups and 603 profiles with conflicts. Claim counts:
2,064 confirmed, 5,854 high, 3,665 medium, 288 low, 487 conflicting
and two unresolved. Archival assessment is not physical file review.

The public projection contains 23,935 profiles, 1,503 organizations,
5,327 affiliations, 12,065 claims and 7,507 source registrations.
All 67 local public data assets verified (150,652,896 bytes); manifest
SHA-256 `aff6d69287b7e9fc1041aa01c46f48dbfd229a9f840a082bbcdd7b142aaa934d`.

## Validation and publication

All 270 Python tests and the automated stratified 200-profile audit passed.
The profile audit does not infer gender from a name.
The static production build and 81 browser checks passed, including 30
accessibility checks at three viewport sizes. Internal links resolved
across 25,497 HTML pages; 52,930 unique external URLs were inventoried,
not all requested live. Full-identifier scanning found zero unexpected
matches across 25,569 public artifacts, 12,926 protected normalized
values and 120 format variants.

[GitHub Pages deployment 46253392822](https://github.com/therealjameswilson/before-oss/actions/runs/46253392822)
succeeded from `16f237423d5724e65a9273ad687a2d5f6179407a`. Live
verification compared all 67 public assets by hash and checked eight
core routes, 51 source-register pages and all 45 new profile routes.
The [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46253392827)
also succeeded. See the [pinned published coverage](https://github.com/therealjameswilson/before-oss/blob/16f237423d5724e65a9273ad687a2d5f6179407a/reports/research_coverage.md).
The [next working checkpoint](research_batch_1084_opening.md) is not part
of this publication.
