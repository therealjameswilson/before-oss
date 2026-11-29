# Batch 1099 — page 189 first-pass release

All 46 printed filings on PDF page 189 have a saved first research
disposition. This does not mean their identities, employers, or physical
files have all been verified. Two had earlier reviews, four were saved in
the [opening checkpoint](research_batch_1099_opening.md), seven in the
[focused checkpoint](research_batch_1099_focused.md), and 33 in the closing
batch. Original names, boxes and row order remain recoverable.

## Findings

The four new verified employer profiles from the preceding two checkpoints
document **Kay Halle** at WGAR, **Maurice Halperin** at the University of
Oklahoma, **Burton Hallowell** at Wesleyan University, and **Nathan
Halpern** at the Securities and Exchange Commission. Maurice Halperin’s
Coordinator of Information appointment is separately represented as an
immediate government assignment. The university and SEC cases do not use
attendance, retrospective titles, or uncertain dates to assert a last
civilian employer. See the checkpoint reports for item citations and
availability, including the SEC Historical Society letter’s retrieval
caveat.

The closing batch saves five qualified Army-entry occupation observations:
telegraph operator, electrician’s apprentice, printing and publishing
work, sales clerk, and aircraft-building work. Each matched name and
protected identifier was checked against a single dated Army row. The
printed codebook, physical pp. 171, 173–175, was inspected visually.
None names an employer, work interval, or OSS transfer. Norman L.
Hallquist’s Army identity match is accepted, but the recorded 5–47 category
does not match the codebook’s 7, 9–47 group; no occupation is decoded.

Norbert A. Halloran, Box 307, and Norbert A. Holloran, Box 343, remain
separate, even though the index shares a protected comparison field. The
Army record spells the surname Holloran. Both printed name lines were
visually inspected; no occupation or school was transferred. Possible
insurance and community-facility directory namesakes, and one entry with
a differing middle initial, are withheld from the public findings.

For the full page: 17 need identity review, 16 require archival review,
five have occupation-only findings, five have verified-employer status,
two have conflicting evidence, and one already had a completed disposition.
These are mutually exclusive research statuses, not counts of claims.

## Reproducibility and coverage

The [closing evidence bundle](../research/evidence-page189-closing_batch-1099_2026-11-29.json)
has SHA-256 `22e311e7b70ad446c39c9420e62be130fc32870844bb87105d79f0d02be56f17`.
The review decisions have SHA-256
`71b9079f28eae34bf49e7520e821397de3d0752cc67bf85ac84a1e23635e1b10`.
Two imports into the checked release copy left 33 unique attempts, eight
review decisions (six accepted Army identity links, one unresolved conflict,
one plausible variant), five affiliations, ten claims, 33 claim-source
links, and eight source registrations. The same 33 reviews were imported
into the working database. All 46 page profiles and all coverage metrics
matched the checked copy; SQLite integrity and foreign keys passed.
No authenticated NARA Catalog request was made.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 of 23,978 | 100.0000% |
| People with a saved research attempt | 19,666 of 23,935 | 82.1642% |
| People with verified employer evidence | 606 of 23,935 | 2.5319% |
| People with verified affiliation evidence | 1,367 of 23,935 | 5.7113% |
| People assessed for archival follow-up | 18,485 of 23,935 | 77.2300% |

There are 35,048 saved attempts, 4,269 people unstarted, 1,259 in progress,
10,913 requiring archival review, 713 possible duplicate groups, and 619
profiles with conflict signals. The database has 9,167 source registrations,
5,231 distinct source documents, and 2,074 confirmed, 5,926 high, 3,868
medium, 311 low, 503 conflicting, and three unresolved claims.
Archival assessment is not physical file examination.

The public projection contains 1,543 organizations, 5,601 affiliations,
12,366 publishable or conflict claims, and 7,799 source registrations.
All 67 exported assets (153,852,094 bytes) match manifest SHA-256
`d358d146e215614e5831bbef2c07d94d8cfcc49184ec3bf1d02d0602c9b549a3`.

## Release checks

All 378 Python tests, the 200-profile stratified audit, and 81 release
browser checks passed, including 30 accessibility checks. Internal links
resolved across 25,538 HTML files; 53,091 external links were inventoried,
not checked exhaustively. The identifier audit checked 25,610 deployable
artifacts against 12,926 normalized identifiers and 120 formatting
variants, with zero unexpected matches. The Pages base-path build passed.

[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46288868696)
succeeded for `cad924598727e9b1beaa2e69cac8ebd9d3858e4c`. The live verifier
matched all 67 public data files and the release manifest, checked eight
core routes including Oil Companies, and loaded 52 source-register pages
and the 44 changed profiles. The two pre-existing page 189 profiles also
opened directly. The [independent GitHub test run](https://github.com/therealjameswilson/before-oss/actions/runs/46288868608)
was still in progress when the live verification finished.
