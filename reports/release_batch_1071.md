# Batch 1071: page 161 and identified-employer correction

Reviewed November 29, 2026 (America/New_York). The 46 distinct page 161
entries have saved research outcomes: 28 identity reviews, nine archival
reviews, five occupation-only results, three conflicts and one earlier
documented employer record that was retained without change. The release
adds **45** first attempts, including the separately saved
[Stanisław Gano review](research_batch_1071_opening.md).

- [Blaž Torkar's archival study](https://zdjp.si/wp-content/uploads/2015/08/Acta-Histriae_20_2012_4_TORKAR.pdf)
  names Anton Galun in the group temporarily posted to the Royal
  Yugoslav Guard Battalion after selection from British captivity and
  before OSS entry. The military assignment is date-bounded at cohort
  level in 1943, and is not a civilian job or a documented exact transfer day.
- [Siegfried Garbuny's obituary](https://www.washingtonpost.com/archive/local/1997/10/13/john-j-grady-rental-firm-founder-dies/08023704-fa10-4f88-9a51-7d9b4bcc01f7/)
  describes postdoctoral economics work at Columbia University after
  his 1938 arrival and independently names his Army and OSS service.
  The first-person Senate testimony and contemporary Army-context
  newspaper corroborate the person and forms of the name. The index
  spelling Siegfriede is preserved. Neither pay nor an appointment as
  a Columbia employee has been established.
- The separate Gano checkpoint documents his Polish military staff
  assignments and identifies contemporary OSS contact, not proof of
  OSS employment. The earlier Robert Gamble evidence was kept intact.
- The Army scan found 12 candidate observations. Seven were accepted,
  two were retained as plausible spelling variants and three were
  recorded as identity conflicts without transferring occupational
  evidence. Six matched records support qualified Army-entry categories,
  not named employers. Both John C. Galloway filings remain separate.
- This batch logs exact-name OSS, occupational and separate official-domain
  discovery, and direct source review for promising candidates. No
  authenticated NARA Catalog API requests were used.

## Employer metric correction

The old headline counted 592 people. The [earlier audit](release_batch_1070.md#employer-metric-caveat)
found 15 counted people with no other named employer after removing
the reviewed generic workplace descriptions. A further check found
that the sources for Gould Cassal identify a program on WOR, **not his
employer**. The corrected count is **576**. This drop is a counting
correction; no employment evidence was removed. The profiles retain
the original workplace descriptions and label the distinction.

A durable review follows the stable affiliation ID, including when older
bundles are replayed into a new database. An unlinked free-text label does
not establish a named employer without explicit review. The same rule
applies to SQLite coverage, public coverage, last civilian employer
charts, employer sectors and geography, featured employers and cases
explicitly marked unnamed in the oil-company filter. A military or
academic affiliation can still be documented independently of employment.

## Reproduction and coverage

`python3 -m scripts.generate_batch1071_page161_bundle` recreates the
main page review: 44 attempts, 44 person updates, eight affiliations,
eight claims, eight source registrations, two organization registrations
(one reused), 31 claim-source links and 12 identity decisions.
SHA-256: `7b59c9dba62c18720e33c3e73e5c8531b90238dff94a474479cad715aed9e5c6`.
Two disposable replays and the live research database passed quick
integrity and foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,399 of 23,935 | 76.8707% |
| People with a verified affiliation | 1,291 of 23,935 | 5.3938% |
| People with a verified identified employer | 576 of 23,935 | 2.4065% |
| People assessed for archival follow-up | 17,264 of 23,935 | 72.1287% |

There are 5,536 not started, 1,262 in progress and 10,652 requiring
archival review. The database contains 33,775 attempts and 8,595
citations across 4,871 distinct sources. Claim confidence: 2,058
confirmed, 5,782 high, 3,513 medium, 288 low, 480 conflicting and
two unresolved. A saved archival assessment is not a completed
physical personnel-file examination.

## Validation and publication

- All 205 Python tests and the automated 200-profile QA gates passed.
  The audit does not infer gender from names.
- The corrected projection has 23,935 profiles, 1,468 organizations,
  5,123 published or qualified affiliations, 7,269 source records and
  11,829 claims. All 67 assets (148,105,089 bytes) match the local
  manifest, SHA-256
  `9e50db7b751449e44621585b9a389adcbc114d4442eb490d1c8211f4d16ca2c6`.
- The static build produced 25,460 HTML files and matched all 23,935
  profiles to the 26 public shards. All 81 bounded browser checks passed,
  including 12 for this release and 30 for accessibility. All internal
  links resolved; 52,759 external URLs were inventoried, not all checked live.
- The privacy scan found zero unexpected matches across 25,532 public
  artifacts against 12,926 protected identifiers and 120 format variants.
- [GitHub Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46234372503)
  deployed commit `8acdcef91bbbd802ef49a0d2c67ea25e147c33b8`. Independent
  live verification matched all 67 assets, eight core routes, 49
  source-register pages and all 45 changed profiles. The live headline
  reports 576 identified employers, and Cassal's live profile retains
  the radio program while making clear that its source names no employer.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46234372528)
  passed.
- The [published coverage report](https://github.com/therealjameswilson/before-oss/blob/8acdcef91bbbd802ef49a0d2c67ea25e147c33b8/reports/research_coverage.md)
  is pinned to this release; the working database advances separately.
