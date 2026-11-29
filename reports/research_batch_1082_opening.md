# Batch 1082 opening: page 172

Twelve first reviews were saved November 29, 2026 (America/New_York).
Fourteen of 46 entries have saved outcomes including earlier R. H.
Goddard and Irving Goff reviews. The remaining 32 await first review.

- Roger Goiran's [published obituary](https://www.washingtonpost.com/archive/local/1999/08/12/obituaries/63226e2e-1007-40f6-9f3f-ef7ba63ba8be/)
  explicitly connects 1930s finance work with the later Army OSS officer.
  A [contemporary diplomatic record](https://history.state.gov/historicaldocuments/frus1938v02/d273)
  corroborates the name and background. Neither identifies the Wall
  Street firm. The Georgetown oral-history transcript and Box 279
  remain specific leads for the employer and sequence.
- [Harvard's campus newspaper](https://www.thecrimson.com/article/1980/3/13/glueck-noted-professor-of-law-dies/)
  dates Sheldon Glueck's Harvard teaching from 1925. The absence of a
  dated independent cross-reference to his OSS file keeps the match
  qualified rather than in the verified totals. No direct transfer is
  inferred, and his named 1950 chair is outside the pre-OSS chronology.
- An [official Army history](https://www.army.mil/article-amp/121984/miss_virginia_hall)
  corroborates Paul Goillot's wartime OSS association without dating his
  prior employer or unit. The later restaurant lead is not projected
  backward.
- Nine Army matches support only dated occupational categories:
  Edward J. Gluvna, Charles A. Gmoser, Robert L. Goad, Roger M. Godin,
  Earl J. Goedde, Clifford J. Goering, William E. Goewey, Mitchell Gold
  and John B. Goldbeck. They do not identify a school, company or
  immediate predecessor. Other Army candidates are not pre-approved.

## Replay and working coverage

`python3 -m scripts.generate_batch1082_opening_bundle` reproduces 12
first reviews, 12 claims, 11 affiliations, 43 claim-source links and
eight source registrations. Bundle SHA-256:
`097a19514d56fd434b15d72310f5f3789a6f695a18a0f1e02be8eb9a1de95ee3`.
Replay with `research/army_review_decisions_2026-11-29_batch1082_opening.csv`.
The targeted test and SQLite integrity and foreign-key checks passed.
No authenticated Catalog request or physical file examination was used.

| Measure | Working SQLite | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,862 of 23,935 | 78.8051% |
| People with a verified affiliation | 1,326 of 23,935 | 5.5400% |
| People with a verified employer or self-employment finding | 588 of 23,935 | 2.4567% |
| People assessed for archival follow-up | 17,706 of 23,935 | 73.9753% |

There are 5,073 unstarted profiles, 1,260 in progress, 10,716 requiring
archival review, 34,242 logged attempts, and 8,817 citations across
5,025 distinct documents. Claim confidence: 2,064 confirmed, 5,845 high,
3,647 medium, 288 low, 487 conflicting, and two unresolved. The public
data still use the Batch 1081 coverage snapshot.
