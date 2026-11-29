# Batch 1078: page 168 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries
remain individually linked. Current outcomes: 23 need identity review,
12 have an occupation or student status without a named employer, four
have documented earlier employers (including the previously reviewed Felix
Gilbert), four require archival review, and three have conflicting
identities. This batch adds 44 first research attempts and one follow-up.

- The [University of Oregon's newspaper scan](https://oregonnews.uoregon.edu/lccn/sn96088460/1932-02-09/ed-1/seq-4.pdf)
  identifies Frank B. Gigliotti as a Presbyterian pastor in Baker in 1932.
  [Mark Hutchinson's scholarship](https://www.rivisteweb.it/doi/10.14647/92605)
  connects the Presbyterian minister Frank Bruno Gigliotti to OSS. Neither
  establishes when he left the pastorate or his immediate predecessor role.
- [Robert Bickers's archival study](https://research-information.bris.ac.uk/files/34815790/Bickers_Thesis_1992.pdf)
  dates Rodney Gilbert's North China Daily News editorship to 1927 and
  departure from staff to 1929. The [Syracuse papers](https://library.syracuse.edu/digital/guides/g/gilbert_r.htm)
  connect the correspondent with OSS. A [1943 telegram](https://history.state.gov/historicaldocuments/frus1943China/d84)
  corroborates a New York Herald Tribune byline; it does not establish the
  date of recruitment or prove that paper was the last employer before OSS.
- The [OSS board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  preserve Carlo Gilardi's own account of working for Donovan's firm before
  he joined OSS in April 1943. The individual source spelling is kept;
  the [contemporary Dartmouth publication](https://archive.dartmouthalumnimagazine.com/article/1943/2/1/letters)
  verifies the canonical firm spelling. Neither proves payroll status, office
  location or whether another affiliation intervened.
- Charlotte J. Gilbert's [published obituary](https://www.washingtonpost.com/archive/local/1981/01/06/exregistry-chief-with-cia-charlotte-gilbert/fc641502-a760-464f-bf55-d8e09f815b2c/)
  places her in Army intelligence during World War I and separately identifies
  her OSS service during World War II. The earlier role is qualified as a
  government affiliation, not assumed to be a civilian appointment or a
  uniformed assignment. British records for Harold Charles Gibson are a
  plausible lead only; their connection to the index filing remains unproven.
- The Army matching review accepted 12 nonshared, name-consistent matches.
  Daniel Gilbert's [March 1945 OSS order](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf)
  corroborates the wartime identity, but the civilian Army category names no
  jurisdiction, employer or office. The two separate Gilbertson filings and
  the Alice E. Gibson–Alice E. St. Clair conflict remain unmerged. An Army
  machinery oiler and a filling-station/parking-lot category are not evidence
  of oil-company employment.
- The [opening checkpoint](research_batch_1078_opening.md) records Elizabeth
  W. Gilboy's Wellesley and Harvard employment, her separate Barnard student
  role, and the wartime identity evidence for John J. Gildee Jr.

## Reproduction and coverage

`python3 -m scripts.generate_batch1078_page168_bundle` produces the 43
main outcomes, 18 claims, 16 affiliations, 68 claim-source links, 17
registered sources, four organization references, and 13 Army decisions.
The last includes one conflict. The main bundle SHA-256 is
`57238c245b22bfe9e8e9c5fdf2c1411e2ae4643948f2c50c7846fba49e03639e`.
Replaying the main bundle and reviews on a disposable copy preserved the
same counts and dispositions; SQLite integrity and foreign keys passed.
No authenticated Catalog API query or physical personnel-file review
was used in this batch.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,716 of 23,935 | 78.1951% |
| People with a verified affiliation | 1,312 of 23,935 | 5.4815% |
| People with a verified employer finding | 584 of 23,935 | 2.4399% |
| People assessed for archival follow-up | 17,566 of 23,935 | 73.3904% |

There are 5,219 unstarted, 1,261 in progress and 10,701 requiring archival
review, with 34,095 saved attempts. Assessment does not mean the physical
file was examined. There are
8,741 source registrations across 4,971 distinct documents, 713 possible
duplicate groups and 603 conflict profiles. Claim confidence across SQLite:
2,062 confirmed, 5,822 high, 3,603 medium, 288 low, 487 conflicting and
two unresolved.

## Validation

- The public projection contains 23,935 profiles, 1,487 organizations,
  5,239 affiliations, 11,969 claims and 7,410 source registrations.
  The local manifest verification matched all 67 assets and 149,596,728
  bytes. Manifest SHA-256:
  `c7cd10d9f52abc9196e463aa35eeaca177fa6d655a7fc809b421f76ac3c55935`.
- The automated 200-profile stratified audit passed all seven checks.
  It does not infer gender from the indexed names.
- All 246 Python tests passed for this release snapshot.
- The Node 24 build and all 84 bounded browser checks passed, including
  30 accessibility checks at phone, tablet and desktop widths. All
  23,935 profiles matched the 26 public shards. All internal links
  resolved across 25,480 HTML pages, with 52,859 external URLs
  inventoried, not all checked live.
- The built site passed the public redaction check: 25,552 artifacts,
  12,926 protected values, 120 formatting variants, zero unexpected
  boundary matches. Two candidates were manifest byte-size numbers.
- [GitHub Pages deployment 46245886721](https://github.com/therealjameswilson/before-oss/actions/runs/46245886721)
  succeeded for commit `4428e774dea5cb653781df4e87af65882959505d`.
  Live verification matched all 67 assets by hash and checked eight core
  routes, 50 source-register pages, and 45 direct profiles. The
  [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  still lists 15 people and 16 historically named companies. The
  [independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46245886727)
  records the separate CI checks.
- [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/4428e774dea5cb653781df4e87af65882959505d/reports/research_coverage.md)
  is pinned to the released snapshot. Subsequent working findings are in
  the [Batch 1079 opening checkpoint](research_batch_1079_opening.md).
