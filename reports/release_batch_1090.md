# Batch 1090: page 180 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries
remain separate and have saved first dispositions, including 12 in the
[opening checkpoint](research_batch_1090_opening.md). This does not mean all
earlier employers or assignments have been identified.

- The opening review documents Sydney Greenbie's 1914 editorial affiliation
  and Norman Greenawalt's earlier teaching, student status, and Coordinator
  of Information affiliation. These do not establish pay terms or an exact
  OSS transfer for these individuals.
- The closing review identifies Raymond M. Greenfield's 1942 civilian sales
  category and George M. Gregely's 1942 automobile-manufacturing category.
  The dated Army records and the original occupation codebook do not identify
  employers. Gregely's matching record has a space in place of the first e;
  the rest of the name and the nonshared protected field agree. Kenneth E.
  Greer's concordant Army entry dates to 1946 and is identity evidence only.
- The [Hoover interview roster](https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8)
  supplies separate Justin L., Mary J. and Robert Greene research leads. The
  individual interviews were not accessible. Their roster entries are not
  treated as earlier jobs or validated assignments. The Robert Greene match
  in particular needs more than a common name.
- The original printed row for Pierre Greffi gives the civilian designation
  and the note “Corsican.” Neither identifies a civilian employer, military
  or resistance posting, or legal nationality.

Page 180 dispositions: 16 `needs_identity_review`, 16
`requires_archival_review`, 11 `occupation_only_found` and three
`needs_temporal_review`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1090_page180_bundle` recreates 34 closing
attempts, two affiliations, five claims, 14 claim-source links, five source
registrations and three Army identity decisions. Two disposable replays kept
34 distinct attempts and three decisions. Closing bundle SHA-256:
`eee388d8dc0d2caa5b9f0ce0b97fc6cfbf7f5c6b04663fc581fd7f2a2fa7170b`.
No authenticated Catalog request or physical personnel-file examination
was part of the batch.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,258 of 23,935 | 80.4596% |
| People with a verified affiliation | 1,340 of 23,935 | 5.5985% |
| People with a verified employer or self-employment finding | 595 of 23,935 | 2.4859% |
| People assessed for archival follow-up | 18,091 of 23,935 | 75.5839% |

There are 4,677 unstarted profiles, 1,259 in progress, 10,816 requiring
archival review, 713 possible duplicate groups, and 603 conflict profiles.
There are 34,639 saved attempts, 8,941 source registrations, and 5,086
distinct source documents. Claim counts: 2,069 confirmed, 5,879 high,
3,753 medium, 294 low, 487 conflicting and two unresolved. Archival
assessment does not mean a physical file was examined.

The frozen public projection has 23,935 profiles, 1,520 organizations,
5,442 affiliations, 12,183 public claims, and 7,606 source registrations.
All 67 public assets (151,920,251 bytes) matched the manifest. Manifest
SHA-256: `229a44bafb0e903c9eed2098556a92bc15e5d391c83ba5ac2a6868e456d1f9ae`.

## Validation and publication

The eight targeted Batch 1090 Python tests passed, including the disposable
replay checks. See the [stratified profile audit](profile_audit.md) and the
[coverage report](research_coverage.md) for the frozen release candidate.
The production build and 81 browser checks passed, including 30
accessibility checks across three viewport sizes. Internal links resolved
across 25,514 HTML pages. The checker inventoried 52,976 distinct external
links; this does not mean every external link was tested live. The public
identifier scan found zero unexpected matches across 25,586 published-form
artifacts, 12,926 normalized identifiers, and 120 format variants.

[GitHub Pages deployment 46269182422](https://github.com/therealjameswilson/before-oss/actions/runs/46269182422)
succeeded from `d5fb0e809ea50cc70d0294b6fef854f93162876f`. The live site
matched all 67 public files to the pinned manifest and opened eight core
routes, 51 source-register pages, and all 46 reviewed direct profiles.
The [independent Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46269182480)
also passed. The [page 181 opening checkpoint](research_batch_1091_opening.md)
is not part of the public site snapshot.
