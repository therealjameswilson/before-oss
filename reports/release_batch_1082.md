# Batch 1082: page 172 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries
remain separately represented and have saved outcomes. This release adds
44 first attempts, including 12 in the [opening checkpoint](research_batch_1082_opening.md).
Two cases had previously been reviewed. Unresolved identities and unverified
employers remain visible; a first review is not a completed life history.

- [Danielle Rae Stein's archival study](https://escholarship.org/content/qt03172259/qt03172259.pdf)
  connects Rudolph Goehr's earlier Berlin radio work with his later OSS
  organizing record. The [French national library](https://catalogue.bnf.fr/ark:/12148/cb14182050k)
  documents a 1938 *Je chante* credit under Rudolph Goer. His work on
  *Musical Pictures* is not evidence that its sponsor, Eastman Kodak,
  employed him; the exact OSS entry date is not established.
- An [original 1941 USDA directory](https://upload.wikimedia.org/wikipedia/commons/4/44/Directory_of_organization_and_field_activities_of_the_Department_of_Agriculture%2C_1941_%28IA_directoryoforgan431step%29.pdf)
  names senior cinematographer George R. Goergens. [National Archives
  film documentation](https://www.archives.gov/publications/prologue/1997/spring/markets.html)
  corroborates the earlier Extension Service work. The Box 278 link
  is not independently verified and remains outside the verified totals.
- Roger Goiran's Wall Street finance work is documented without a named
  firm. Sheldon Glueck's Harvard appointment remains a qualified
  identity link. Paul Goillot's Army history confirms OSS association,
  not an employment or service relationship preceding OSS.
- Two private same-field Army leads have unresolved name differences:
  John L. Glynn and Constantine Glyptis. J. C. Godby's matching Army
  entry is dated November 1945, after OSS closed. None of the three
  occupation codes is promoted to a pre-OSS claim. The nine opening
  Army occupations name no workplaces.

Page dispositions: 31 `needs_identity_review`, one
`needs_temporal_review`, 12 `occupation_only_found`, and two
`requires_archival_review`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1082_page172_bundle` reproduces 32 first
reviews, five claims, four affiliations, 13 claim-source links, seven
source registrations, and three Army decisions. A second disposable
replay added no duplicate decisions. Bundle SHA-256:
`6212de50738a912607bef594f69b9efa5b46fd1f9f535be65958e9ab42e1414e`.
SQLite passed integrity and foreign-key checks. No authenticated Catalog
request or physical personnel-file review was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,894 of 23,935 | 78.9388% |
| People with a verified affiliation | 1,327 of 23,935 | 5.5442% |
| People with a verified employer or self-employment finding | 588 of 23,935 | 2.4567% |
| People assessed for archival follow-up | 17,738 of 23,935 | 74.1090% |

There are 5,041 unstarted profiles, 1,260 in progress, 10,717 requiring
archival review, 34,274 logged attempts, 8,824 source registrations and
5,031 distinct source documents. There are 713 possible duplicate groups
and 603 profiles with conflicts. Claim counts: 2,064 confirmed, 5,848
high, 3,649 medium, 288 low, 487 conflicting and two unresolved. Archival
assessment is not physical file examination.

## Local validation

- The public projection contains 23,935 profiles, 1,502 organizations,
  5,305 affiliations, 12,043 claims and 7,493 source registrations.
  All 67 public data assets verified (150,433,671 bytes); manifest SHA-256
  `b7b858c5102fc962e102700b55d198170bf6978a305709b1294fd9771cacaa99`.
- All 266 Python tests and the automated stratified 200-profile audit
  passed. The profile audit does not infer gender from a name.
- The production build and 84 browser checks passed, including 30
  accessibility checks at three screen sizes. Internal links resolved
  across 25,495 HTML pages; 52,922 unique external links were inventoried,
  not all requested live.
- Public redaction found zero unexpected full-identifier matches across
  25,567 artifacts, 12,926 protected values and 120 formatting variants.
  Two coincidentally matching manifest byte counts were verified false
  positives.

## Publication

[GitHub Pages deployment 46252028207](https://github.com/therealjameswilson/before-oss/actions/runs/46252028207)
succeeded for `836f9e771b6b15e7bec2a9b05468f24ffaa1a4cc`. Live verification
compared all 67 assets by hash and checked eight core routes, 50 source
register pages and all 44 newly reviewed profiles. The independent
[Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46252028260)
also passed. The
[pinned published coverage](https://github.com/therealjameswilson/before-oss/blob/836f9e771b6b15e7bec2a9b05468f24ffaa1a4cc/reports/research_coverage.md)
is separate from the [Batch 1083 working checkpoint](research_batch_1083_opening.md).
