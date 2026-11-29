# Batch 1081 opening: page 171

Seven first reviews were saved November 29, 2026 (America/New_York),
after the Batch 1080 public release. Nine of the 46 printed entries on
page 171 now have saved outcomes, including the earlier Frank A. Gleason
and Nelson Glueck reviews. The remaining 37 have not been started.

- The [Truman Library's finding aid](https://www.trumanlibrary.gov/library/personal-papers/s-everett-gleason-papers)
  dates Sarell Everett Gleason Jr.'s teaching at Harvard (1930–1938)
  and Amherst (1938–1942). A [1930 Harvard campus newspaper](https://www.thecrimson.com/article/1930/12/2/baxter-announces-adams-house-staff-pthe/)
  identifies him by his full name and title. Amherst is the last documented
  civilian employer before wartime service. The archive groups consultancy,
  military commission and OSS placement in one wartime interval; no
  immediate predecessor is asserted. The application and orders provide
  specific archival follow-up.
- George W. Glass Jr., Joseph H. Glass, Paul A. Gliottone, Miecislaus S.
  Glodek and Howard S. Glover have five dated occupation-only findings.
  Each independently agrees with a nonshared protected Army field.
  The Army codes do not name a civilian employer or identify an
  immediate OSS predecessor.
- Theodore C. Gleysteen's July 29, 1946 trade-journal lead points to a
  possible wartime identity, but the scan was access-blocked and the
  onset of advertising work is unverified. His family's mission affiliation
  is not assigned to him. Specific follow-up is logged for Box 276 and
  the original issue through a library.

## Replay and working coverage

`python3 -m scripts.generate_batch1081_opening_bundle` reproduces the seven
reviews, seven claims, seven affiliations and 26 claim-source links. Bundle
SHA-256 `c29dc76010b47675fb274c187ce0fc695bcf29e27f63d519139a23391c6ff501`.
Replay with `research/army_review_decisions_2026-11-29_batch1081_opening.csv`.
The targeted test and SQLite integrity and foreign-key checks passed.
No authenticated Catalog request or physical file examination was used.

| Measure | Working SQLite | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,813 of 23,935 | 78.6004% |
| People with a verified affiliation | 1,320 of 23,935 | 5.5149% |
| People with a verified employer finding | 587 of 23,935 | 2.4525% |
| People assessed for archival follow-up | 17,661 of 23,935 | 73.7873% |

The working database contains 5,122 unstarted profiles, 1,260 in progress,
10,711 requiring archival review, 34,193 attempts, 8,796 citation records
and 5,013 distinct source documents. Claim confidence: 2,063 confirmed,
5,837 high, 3,632 medium, 288 low, 487 conflicting and two unresolved.
The deployed counts remain those of Batch 1080.
