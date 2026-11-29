# Batch 1084: page 174 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed rows
remain separately represented. The release adds 44 first reviews
including 12 in the [opening checkpoint](research_batch_1084_opening.md);
two entries already had saved outcomes. A first review does not
equal a finished prehistory.

- Ann Lorene Goodpasture's [Civil Service transfer authorization](https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10193-10079.pdf#page=253)
  explicitly names the War Relocation Authority as her immediate
  predecessor and OSS as the receiving agency. The form is dated
  February 21, 1944; the exact work handover date is not inferred.
- Her [employment summary](https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10193-10079.pdf#page=259)
  and [federal employment application](https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10193-10079.pdf#page=268)
  identify Elko Photographic Finishing Co. as the latest reported
  civilian employer before her March 1942 federal work. They give
  January and February 1942 endpoints respectively; the public
  record retains both without selecting one. They also document
  work with emergency management and price administration, without
  assigning separate or exact federal payroll dates.
- Goodpasture's part-time University of Oklahoma payroll work is
  separately documented from her education. Earlier employment,
  last civilian employment, and immediate federal affiliation are
  three distinct claims.
- William L. Gomory's [1933 patent](https://patentimages.storage.googleapis.com/fd/68/08/98db435ce2573d/US1933108.pdf)
  names Standard Oil Development Company as assignee. This does
  not establish payroll or verify the Box 281 identity. No employment
  or Oil Companies listing was added. The Nicholas Golovin and Ruth
  Goodhue namesake leads remain unassigned. Competing and misspelled
  Army leads for Rudolf Gomez, Ismar Goodman, and Allyn Goode are
  preserved as review evidence, not displayed as occupations.

Page dispositions: 22 `needs_identity_review`, ten
`occupation_only_found`, ten `requires_archival_review`, two
`verified_employer_found`, one `documented_prewar_employer_found`,
and one `needs_temporal_review`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1084_page174_bundle` recreates 32
closing attempts, six affiliations, six claims, 20 claim-source
links, six source registrations and four Army decisions. Two replays
in a disposable SQLite copy did not duplicate attempts or decisions.
Bundle SHA-256:
`8ed69e805ced34422e11e2c41d19b4af72ce4b2046816d908304e94f57fb025f`.
SQLite passed integrity and foreign-key checks. No physical personnel
file or authenticated Catalog API request was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,983 of 23,935 | 79.3106% |
| People with a verified affiliation | 1,331 of 23,935 | 5.5609% |
| People with a verified employer or self-employment finding | 590 of 23,935 | 2.4650% |
| People assessed for archival follow-up | 17,825 of 23,935 | 74.4725% |

There are 4,952 unstarted profiles, 1,260 in progress, 10,738 marked
as requiring archival review, 34,363 logged attempts, 8,848 citation
registrations and 5,040 distinct documents. There are 713 possible
duplicate groups and 603 profiles with conflicts. Claim counts:
2,066 confirmed, 5,859 high, 3,675 medium, 288 low, 487 conflicting
and two unresolved. Archival assessment is not physical file review.

The public projection contains 23,935 profiles, 1,504 organizations,
5,343 affiliations, 12,082 claims and 7,517 source registrations.
All 67 local data assets verified (150,838,034 bytes); manifest
SHA-256 `55a68d0389878e4a27c9c43a28c132052f4b4cb26df5d11f0bcffaa74ef31390`.

## Validation and publication

SQLite integrity, the automated stratified 200-profile audit and all
274 Python tests passed. Run the Python suite after the release import
has finished: one legacy test reads an immutable SQLite snapshot,
which must not be open while another process writes to the database.
The production build and 81 browser checks passed, including 30
accessibility checks across three viewport sizes. Internal links resolved
across 25,498 HTML pages; 52,932 external URLs were inventoried, not all
requested live. The full-identifier scan found no unexpected matches
across 25,570 artifacts, 12,926 protected normalizations and 120
formatted variants.

[GitHub Pages deployment 46254989343](https://github.com/therealjameswilson/before-oss/actions/runs/46254989343)
succeeded from `bf71b03a237710515cc020ea76c7d9f233784239`. Live
verification compared all 67 public assets by hash and checked eight
core routes, 51 source-register pages and all 44 new profile URLs.
The [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46254989345)
also succeeded. See the [pinned published coverage](https://github.com/therealjameswilson/before-oss/blob/bf71b03a237710515cc020ea76c7d9f233784239/reports/research_coverage.md).
The [page 175 opening checkpoint](research_batch_1085_opening.md) is not
yet incorporated into the published dataset.
