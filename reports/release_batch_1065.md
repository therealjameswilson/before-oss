# Batch 1065: page 155 research and release audit

Research date: November 28, 2026 (America/New_York).

## Reviewed evidence

- All 46 printed rows have separate active profiles and saved dispositions:
  20 archival reviews, 13 identity reviews, ten occupation-only results,
  two documented prewar employers, and one verified employer result. Louis
  Frechtling's [opening checkpoint](research_batch_1065_opening.md) is
  distinct from the subsequent 45 records.
- Lois Frauenheim's 1944 OSS interview explicitly names Department of
  Agriculture finance work before her October 1941 entry into the wartime
  organization. The interview retrospectively calls it OSS, which was not
  established until June 1942. The Coordinator of Information is a separate,
  qualified affiliation, not proof of an individually dated transfer.
- The 1937 Shanghai directory places Hamner Freeman at Tobacco Trading
  Corporation, his last documented civilian employer before military
  service. The OSS Society memoir records his Fourteenth Air Force transfer
  in October 1944 and his subsequent OSS assignment in November. The
  contemporary transfer order was not reviewed. His tobacco employer and
  immediate military posting have distinct types and claims.
- The January 1942 Supreme Court journal records Genevieve Fredsall's
  admission to practice before that court. It is a professional affiliation,
  not a job with the Court. A later official record corroborates the unusual
  exact name but does not supply pre-OSS employment.
- The frozen, 9,200,232-record Army bulk file yields ten hits among 14
  eligible private identifiers. Nine names are exact or compatible. Herbert
  Freidlein's Army spelling, Friedlein, has independent corroboration in the
  Iowa city register and a Veterans Affairs burial-record transcription.
  The indexed spelling and Box 252 remain intact. Ten visually checked
  codebook decodings are qualified occupation observations, not employment
  or unit claims. Two indeterminate filling-station/parking-lot categories
  do not add oil-company employers.
- Exact-name, variant, NARA/CIA/LoC domain and employment/directory searches
  supplied discovery leads. Selected documents and rejection reasons are
  carried in the evidence bundle. An absent bulk result or search listing is
  not a finding that someone had no employer. No authenticated NARA Catalog
  API queries were used.

## Reproduction and coverage

The page-155 dossier is regenerated with
`python3 -m scripts.generate_batch1065_page155_bundle`.
SHA-256: `d76fb2c624035788647b8a9158c4a752326ccb69e914184aa09acb165c9e971a`.
Two disposable replays and the canonical import applied 16 source
registrations, five organizations (three reused), 15 affiliations,
17 claims (two withheld), 60 claim-source links, and 45 person updates
and first-attempt checkpoints. SQLite integrity and foreign-key checks
passed, as did all seven gates of the automated 200-profile audit. The
audit's gender stratum still needs independently sourced demographic data.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Index rows linked | 23,978 of 23,978 | 100% |
| People with a saved research attempt | 18,127 of 23,935 | 75.7343% |
| People with a verified affiliation | 1,272 of 23,935 | 5.3144% |
| People with a verified employer | 584 of 23,935 | 2.4399% |
| People assessed for archival review | 17,006 of 23,935 | 71.0508% |

Archival-review coverage is not a count of files physically examined.
There are 5,808 not-started people, 1,262 in progress, and 10,585 flagged
for archival review. There are 33,503 attempt records and 8,472 citations
across 4,776 unique documents. The exact status, confidence, personnel
category, and possible-duplicate counts are in the
[immutable release coverage report](https://github.com/therealjameswilson/before-oss/blob/16105121338fcc4edb86cb4adb371713ed790052/reports/research_coverage.json).

## Local verification

- All 176 Python tests passed. The public projection contains 23,935
  profiles, 1,447 organizations, 5,023 affiliations, 7,159 sources, and
  11,724 published, qualified or conflict claims. The local verifier
  matched all 67 assets (146,596,291 bytes) against the manifest.
- All 81 bounded browser tests passed on desktop, phone and tablet,
  including accessibility, search, the oil-company category, case-specific
  evidence and direct links. The project-path build generated 25,438
  pages, and all internal links resolved. The check inventoried 52,672
  external URLs; it did not attempt to open each one.
- The public artifact audit checked 25,510 artifacts against 12,926
  normalized service identifiers and 120 formatting variants, with zero
  unexpected matches.
- The next individual review covers PDF page 156. This release leaves
  129 pages with unstarted records; it is not a completed prehistory.

## Publication

- [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46226338500)
  succeeded from commit `16105121338fcc4edb86cb4adb371713ed790052`.
  Independent live verification matched all 67 assets, eight core routes
  including the oil-company directory, all 48 source-register pages, and
  all 46 direct profile routes covered by the two dossiers.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46226338479)
  passed. GitHub forced several older actions to run on Node.js 24 rather
  than 20; this did not affect the deployment.
- The [Batch 1066 opening checkpoint](research_batch_1066_opening.md) now
  includes Herman Friis and is deliberately not in the published counts.
