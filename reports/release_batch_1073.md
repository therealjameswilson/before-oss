# Batch 1073: page 163 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries on
page 163 remain individually recoverable and each has a saved outcome:
25 identity reviews, 11 archival reviews, nine occupation-only findings,
and one qualified earlier employer finding. The release adds 46 first
attempts: 44 in the main bundle and two in the
[opening reviews](research_batch_1073_opening.md).

- The [opening reviews](research_batch_1073_opening.md) document James
  Gaul's American School of Prehistoric Research fellowship and Harvard
  doctoral study. Neither is classified as employment. Rouben Gavoor's
  reported federal employer is a medium-confidence earlier finding,
  not an immediate or last civilian employer.
- Nine accepted Army identity links support occupation categories, such
  as machinist, retail manager, and fishing or oystering. The records
  do not identify employers or fix the interval before OSS service.
- A wartime OSS roster names Hugh S. Garry. The original index has Hugh
  S. Gary, and its protected Army identifier is shared with a different
  indexed name. No Army occupation was transferred to either profile.
  Vestal and Josepsh remain in their printed forms and the Army spellings
  are separate, unconfirmed leads. The candidate review records nine
  acceptances and three cases needing more identity evidence.
- Exact-name historical and occupational searches, official-site checks,
  and targeted corroboration were recorded. No authenticated NARA
  Catalog API request was used.

## Reproduction and coverage

`python3 -m scripts.generate_batch1073_page163_bundle` recreates 44 first
attempts and updates, nine affiliations, ten claims, five source
registrations, 39 claim-source links and 12 candidate decisions.
Bundle SHA-256:
`901a6899c0a851b6d44085c4c20c35cd5f5414682b292b6d4cececabc0c418c0`.
Repeated disposable replays and the canonical import passed integrity and
foreign-key checks.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked index rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,490 of 23,935 | 77.2509% |
| People with a verified affiliation | 1,295 of 23,935 | 5.4105% |
| People with a verified identified employer | 576 of 23,935 | 2.4065% |
| People assessed for archival follow-up | 17,355 of 23,935 | 72.5089% |

There are 5,445 not started, 1,262 in progress and 10,672 requiring
archival review. The database holds 33,866 attempts and 8,625 source
registrations across 4,891 distinct documents. Claim confidence: 2,058
confirmed, 5,790 high, 3,531 medium, 288 low, 480 conflicting, and two
unresolved. Archival assessment is not a physical file review.

## Validation

- All 215 local Python tests and the seven automated gates in the
  200-profile audit passed. The audit does not infer gender from names.
- The public projection has 23,935 profiles, 1,471 organizations, 5,146
  affiliations, 7,299 source registrations and 11,855 claims. The local
  verifier matched all 67 assets (148,414,895 bytes) against manifest
  SHA-256 `3629a3866ec2e27c0e88a85df287f495ddd95604e958e3f5a08f424fa433dad7`.
- The project-base-path build produced 25,463 HTML pages and all 23,935
  profiles matched the 26 directory shards. All 81 browser checks passed,
  including 12 batch checks and 30 accessibility checks. Internal links
  resolved. The link checker inventoried 52,777 external URLs; it did not
  check them all live.
- The privacy scan checked 25,535 artifacts against 12,926 protected
  identifiers and 120 format variants. It found zero unexpected matches.

## Publication

- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46236918457)
  succeeded from commit `36bf08b18647c132458165ad57e8f0ad3f7e0331`.
  Independent live verification matched all 67 public assets, eight core
  routes, 49 source-register pages and all 46 changed profiles. The
  [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  was checked separately and returned the expected page.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46236918470)
  passed. Its test environment includes pytest, which is not installed on
  the local system Python used for the unittest run.
- [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/36bf08b18647c132458165ad57e8f0ad3f7e0331/reports/research_coverage.md)
  is pinned to the release. The [Batch 1074 opening checkpoint](research_batch_1074_opening.md)
  records three subsequent reviews in the working database.
