# Batch 1096: page 186 research and release audit

All 46 printed page 186 filings remain separate and have a saved first
disposition: six in the [opening review](research_batch_1096_opening.md)
and 40 in this closing review.

- The [OSS Board of Officers](https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=159)
  records Harold H. Guynup's first-person account of truck driving and Army
  basic training at Camp Lee. The 1942 Army entry separately records an
  institutional-attendant category. Both observations are preserved without
  naming an employer or declaring which civilian job was last.
- Otto E. Gutman's matched Army occupation applies only to his one-t
  filing; the two-t Otto E. Guttman filing remains separate. The Norbert
  C. Guy/Guy E Norbert and Gerald A. Gutman/Leo Pollard conflicts do not
  supply an occupation or justify a merger.
- Walter M.P. Haas has a supported Haass variant through all three
  initials, private grade and a nonshared protected field. That comparison
  is distinct from the unresolved Julius Haas/Hass surname discrepancy.
  Anthony J. Guzzardo's 1946 entry supplies no pre-OSS occupation.
- The earlier French Army affiliation of Louis Guyomard and the French
  resistance affiliations of Jeannette Guyot are distinct from civilian
  employers. Named teaching posts for the Ramon Guthrie candidate and
  the 1942 War Production Board role of a Herbert L. Gutterson candidate
  remain withheld while their OSS identity link is missing.

Page dispositions: 25 `needs_identity_review`, eight
`requires_archival_review`, seven `occupation_only_found`, three
`needs_temporal_review`, and three `conflicting_sources`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1096_page186_closing` reproduces 40
attempts, six affiliations, 10 claims, 32 claim-source links, eight source
registrations and eight Army decisions. Repeat imports retained 40
distinct attempts and five accepted plus three conflicting decisions.
All 40 IDs were checked against the exact starting queue, and SQLite
integrity and foreign keys passed. No authenticated Catalog request or
physical personnel-file examination was made. Closing evidence SHA-256:
`6fb9b359aa710fed4c82106336033c131a2eb6fa8adadf5afdeb1225c5c80eb4`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,531 of 23,935 | 81.6002% |
| People with verified affiliations | 1,357 of 23,935 | 5.6695% |
| People with verified employer or self-employment evidence | 600 of 23,935 | 2.5068% |
| People assessed for archival follow-up | 18,350 of 23,935 | 76.6660% |

4,404 people have no first attempt, 1,259 are in progress, and 10,877
require archival review. In the corpus: 713 possible duplicate groups,
613 conflict profiles, 34,913 attempts, 9,068 source registrations and
5,164 distinct source documents. Claims: 2,072 confirmed, 5,909 high,
3,825 medium, 302 low, 497 conflicting and two unresolved.
Archival assessment does not mean physical personnel-file examination.

The public projection contains 23,935 people, 1,537 organizations,
5,545 affiliations, 12,298 public claims and 7,716 public source
registrations. All 67 data assets (153,103,458 bytes) matched the manifest.
Manifest SHA-256:
`b22bcda1f307b7c74084b4b192ff5d87e92ba06613e40e1949a31212b4f5493e`.

## Validation and publication

354 Python tests, the production build, the stratified 200-profile audit
and 81 browser checks passed, including 30 accessibility checks at three
viewport sizes. Internal links resolved across 25,532 HTML pages; 53,041
distinct external links were inventoried, not all checked live. The
identifier scan found no unexpected matches across 25,604 deployed-form
artifacts, 12,926 normalized identifiers and 120 format variants.

[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46281157980)
and the [independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46281157955)
both succeeded for release `95541b0efc3fff6ccf5cae19d16aaedb869ea93b`.
Live verification matched all 67 public data assets and checked eight
site routes, 52 source-register URLs and all 46 page 186 direct profiles.
