# Batch 1078 opening: page 168

Two first research outcomes were imported into the working database on
November 29, 2026 (America/New_York). Neither is included in the Batch 1077
public dataset. The printed rows and normalized identities remain separate
from the named affiliations and wartime evidence.

## Evidence reviewed

- **Elizabeth W. Gilboy, row 44 — documented earlier employers.** The
  [Harvard Crimson, January 28, 1930](https://www.thecrimson.com/article/1930/1/28/economic-research-at-harvard-recently-aided/),
  identifies Elizabeth L. Waterman as a former Wellesley College economics
  instructor and an incoming research committee executive secretary at
  Harvard. [Bjerkholt's archival study](https://www.econstor.eu/bitstream/10419/165961/1/877412162.pdf)
  documents the appointment under Gilboy; an
  [archival biographical sketch](https://www.irwincollier.com/harvard-nine-radcliffe-graduate-students-petition-to-attend-economics-seminary-1926/)
  connects her to OSS as an economist. Neither employer is marked as
  immediate pre-OSS or as the last civilian employer. The
  [Barnard inventory](https://archives.barnard.edu/sites/default/files/inline-files/alumnae_biographical_files_inventory_0.pdf)
  supports a separately typed student relationship, not employment.
- **John J. Gildee Jr., row 46 — archival review.** The
  [Daily Iowan, September 12, 1945](https://dailyiowan.lib.uiowa.edu/DI/1945/di1945-09-12.pdf),
  and [E. Bruce Reynolds's Cambridge volume](https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf)
  corroborate the indexed Major's wartime identity by name, suffix and
  rank. They do not establish a prior employer, occupation or transfer.
  Postwar ranks were not backdated. The remaining question is for the
  indexed personnel file or independently dated documentation.

## Replay and working coverage

- `python3 -m scripts.generate_batch1078_gilboy_bundle` — SHA-256
  `1222e37d0268a909bb9b0c11c590ba2c95b947f647d29efec27e3b8196055d9b`.
- `python3 -m scripts.generate_batch1078_gildee_bundle` — SHA-256
  `7d3bc5f06c6256a67cea0e8c6aca5108359683214467e0370a3aefca907225be`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,674 of 23,935 | 78.0196% |
| People with a verified affiliation | 1,310 of 23,935 | 5.4732% |
| People with a verified employer finding | 582 of 23,935 | 2.4316% |
| People assessed for archival follow-up | 17,524 of 23,935 | 73.2150% |

There are 5,261 unstarted profiles (42 on page 168), 1,262 in progress,
10,698 requiring archival review and 34,052 saved attempts. The evidence
register has 8,724 registrations across 4,958 distinct documents. Claim
confidence: 2,061 confirmed, 5,820 high, 3,588 medium, 288 low, 487
conflicting and two unresolved. No authenticated Catalog query or physical
file review was used for either opening case.

All 241 Python tests passed with the two openings included. SQLite's
integrity check was clean, with zero foreign-key errors.
