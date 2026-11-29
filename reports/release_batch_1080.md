# Batch 1080: page 170 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries
remain distinct and have a saved outcome. This batch contains 45 first
research attempts (12 in the [opening checkpoint](research_batch_1080_opening.md))
and one substantive follow-up for Joseph F. Gioia. It does not turn a
search without a defensible result into a completed life history.

- [Robert C. Ginke's published life account](https://www.konrad-behlman.com/obituaries/robert-charles-ginke)
  distinguishes work for Dunphy beginning in 1935, later civilian
  employment at [Burger Boat](https://www.burgerboat.com/about/history/),
  and the Navy's selection of Ginke for an OSS project after his 1944
  Navy entry. The exact hire and assignment dates are not established.
- [Wisconsin Historical Society records](https://www.wisconsinhistory.org/record/image/W012IAK/john-a-glander-photographer)
  describe the Manitowoc photographer Henry J. Glander. This is a
  qualified Box 270 identity lead, excluded from verified employer totals.
- The Army entry corroborates only one of the two Walker F. Givan
  filings. The separate Frederick K. Glasbrenner Army attribution was
  rejected because the source names Robert S. Mantho and the protected
  field is shared. Neither pair was merged. No occupation was transferred.
- Raymond G. Gjessing gained a second NARA locator, Roll 136(2),
  personnel range 113–174. Haralambos Ginis's memorial entry describes
  wartime OSS association, not pre-OSS employment. Army occupations,
  Tor Gjesdal's qualified matches, Marcello Girosi's radio contribution,
  and George G. Glamack's student and sports affiliation retain their
  original limitations.

Page dispositions: 30 `needs_identity_review`, one
`needs_temporal_review`, seven `occupation_only_found`, six
`requires_archival_review`, one `conflicting_sources`, and one
`verified_employer_found`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1080_page170_bundle` reproduces the
34-review continuation, seven claims, four affiliations, 17 claim-source
links, nine source registrations and five Army decisions. No duplicate
decision was added on a second disposable replay. Evidence bundle SHA-256:
`d1b2f7c8d2727a0487933caedc30a6a7d0abefe199d38ad39d094e581e6b962a`.
The canonical SQLite integrity and foreign-key checks passed. No authenticated
Catalog API request or physical personnel-file review was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,806 of 23,935 | 78.5711% |
| People with a verified affiliation | 1,319 of 23,935 | 5.5108% |
| People with a verified employer finding | 586 of 23,935 | 2.4483% |
| People assessed for archival follow-up | 17,654 of 23,935 | 73.7581% |

There are 5,129 unstarted profiles, 1,260 in progress, 10,711 marked for
archival review, and 34,186 logged attempts. Archival assessment is not
physical file examination. The evidence register contains 8,790 citation
registrations across 5,010 distinct documents. There are 713 possible
duplicate groups and 603 profiles with a conflict. Claim confidence:
2,063 confirmed, 5,835 high, 3,627 medium, 288 low, 487 conflicting, and
two unresolved. These are counts of claims, not people.

## Local validation

- The public projection contains 23,935 profiles, 1,498 organizations,
  5,271 affiliations, 12,007 claims and 7,459 source registrations.
  The local verifier checked all 67 assets (150,048,601 bytes); manifest
  SHA-256: `8f7676ff8015f15e6b9b2351ee249ae3917986a02eeb9ea2c64c0f5b9c3a160e`.
- All 258 Python tests and the automated 200-profile stratified audit
  passed. The audit does not infer gender from names.
- The Node 24 production build and all 81 bounded browser checks passed,
  including 30 accessibility checks at three screen sizes. All internal
  links resolved across 25,491 HTML pages. The 52,900 external URLs were
  inventoried, not all requested live.
- Public redaction found zero unexpected full-identifier matches across
  25,563 artifacts, 12,926 protected values and 120 formatting variants.

## Publication

[GitHub Pages deployment 46248911035](https://github.com/therealjameswilson/before-oss/actions/runs/46248911035)
succeeded for `bd0e705b9b5a06eac2249c15c09ba7c8eb71d901`. Live verification
compared all 67 public assets by hash and checked eight core routes, 50
source-register pages and all 46 updated person pages. The independent
[Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46248911103)
also passed. The published
[coverage snapshot](https://github.com/therealjameswilson/before-oss/blob/bd0e705b9b5a06eac2249c15c09ba7c8eb71d901/reports/research_coverage.md)
is pinned to this deployment. Later working cases are recorded in the
[Batch 1081 opening checkpoint](research_batch_1081_opening.md).
