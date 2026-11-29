# Batch 1105 — first reviews complete on page 195

The [opening](research_batch_1105_page195_opening.md), [Army and namesake
checkpoint](research_batch_1105_page195_army_names.md), and closing work
account for all 46 printed filings on page 195. Three have verified
named-employer statuses, four have occupational or student observations,
31 await identity review, one awaits chronology review, and seven require
archival examination. This is a first-pass disposition for each filing,
not a claim that all earlier roles or personnel files have been found.

The closing work saves 28 first attempts, 13 private comparison claims,
and 31 source links. None of its comparisons changes an earlier employer
or adds an unverified affiliation.

- The [1945 Army Register](https://archive.org/details/officialarmyregi1945unit)
  lists John P. Harris on printed page 404 with a different protected
  field from the OSS filing. The digitized [69th Infantry Division
  General Orders No. 19](https://worldwartwoveterans.org/wp-content/uploads/2024/10/66th-INFANTRY-DIVISION-General-Order-Part-1-of-2.pdf),
  physical PDF page 177, give an Army sergeant named John B. Harris Jr.,
  not an independently linked posting for the indexed captain. The
  order's original heading gives the 69th Division and March 23, 1945,
  notwithstanding the host's mixed-file label. Different fields and
  different grades do not establish a match; no numbers are reproduced.
- Eight short, digit-only index fields were also compared with a padded
  form against the Army bulk file as an exploratory check. None hit.
  The standard eight-digit exact comparator is unchanged, and no
  absence-of-service conclusion is drawn. The officer roster guide is
  organized by unit; the relevant unit must first be identified.
- The [Smithsonian finding aid](https://sova.si.edu/record/naa.2009-27)
  documents a same-name Marvin Harris's Army Transportation Corps
  service beginning in 1945 and an ensuing academic career, not the
  identity of this filing or a pre-OSS role. A later [Tulane editorial
  record](https://liberalarts.tulane.edu/mari/about/history) likewise
  does not establish Margaret Harrison's earlier work. No Ruth Harris
  biography is assigned from the related-name photo collection.
- The index and displayed filings preserve Donald **Macra** Harris,
  the comma printed after **Martin Henry**, and the `0`-shaped grade
  in Thomas F. Harris's line. This release does not infer a branch from
  Capt. or Major or expand initials from a plausible namesake.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 | 100.0000% |
| People with a saved research attempt | 19,939 / 23,934 | 83.3083% |
| People with verified named employer evidence | 617 / 23,934 | 2.5779% |
| People with verified affiliation evidence | 1,395 / 23,934 | 5.8285% |
| People assessed for archival follow-up | 18,736 / 23,934 | 78.2819% |

There are 35,324 attempts, 3,995 people awaiting a first attempt, 714
possible duplicate groups, 617 conflict signals, and 9,410 source
registrations covering 5,431 distinct documents. Across claim types:
2,075 confirmed, 5,975 high, 3,937 medium, 399 low, 504 conflicting,
and five unresolved. The [coverage report](research_coverage.json)
has the full research-status and personnel-category distributions.

## Verification and continuation

The closing bundle replayed idempotently. All source-record fields
match the preceding checkpoint. SQLite integrity and foreign-key
checks, 443 Python tests, and the 200-profile audit passed. The index
does not supply a gender field; the audit reports this limitation
instead of inferring it from names. The release has 23,934 profiles,
1,558 organizations, 5,695 public affiliations, 12,484 public or
visibly disputed claims, and 7,927 public source registrations.

The GitHub Pages-base build produced 25,560 HTML pages. All internal
links resolve; external citation URLs were inventoried separately.
All 23,934 rendered profiles match the 26 public data shards and
seven former profile routes still resolve. The private-identifier
scan found zero unexpected matches in 25,632 rendered or published
files. All 67 public data assets matched the local manifest
(155,131,427 bytes; SHA-256
`02a0ffc4e73d63e16f25763326ff4eae45294cb373b9d016198b33ed2ae0de2b`).
All 81 release browser checks passed, including 30 accessibility checks
across desktop, phone, and tablet. Two independent clean production
builds produced matching path-and-byte checksums.

GitHub [tests](https://github.com/therealjameswilson/before-oss/actions/runs/46307474076)
and [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46307474038)
passed for release commit `4bbc50504329b49afd0e2270ed7500c858537c6e`.
The deployed site independently matched all 67 manifest assets, eight
core routes, 53 source-register pages, and all 44 direct profile URLs
edited by the release evidence bundles.

Closing bundle SHA-256:
`b50344199786d182f76576d62af5064291691915c73566eb25b663a4818f4e63`.
The protected continuation copy is
`research/backups/batch1105-page195-release.sqlite` in the active
checkout. No authenticated Catalog request was made. Next: page 196,
including the separate James D. Hart entries and Minnie Alice
Harrison's Women's Army Corps filing.
