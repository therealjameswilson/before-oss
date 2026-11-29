# Batch 1081: page 171 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries on
page 171 remain separately represented and have saved outcomes. The
batch adds 44 first attempts, including seven in the
[opening checkpoint](research_batch_1081_opening.md). Two profiles had
already been reviewed. Neither an unresolved identity nor a search with
no defensible result is treated as a completed life history.

- A [May 1944 OSS board report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  names Corporal Parnell P. Glass and states that he transferred to OSS
  from an Army replacement depot in Italy. The depot's name or number
  and the exact transfer date are unstated. Drafting work in the same
  entry is later OSS work, not verified pre-OSS civilian work.
- [Curtis Glenn's published life account](https://www.moneyandking.com/obits/curtis-glenn/)
  names the Army Air Corps and IX Troop Carrier Command before OSS
  recruitment in 1944. Army-entry evidence independently corroborates
  his identity and branch. The exact immediate unit transfer and his
  civilian employer remain unverified.
- The [Truman Library](https://www.trumanlibrary.gov/library/personal-papers/s-everett-gleason-papers)
  documents Sarell E. Gleason Jr.'s Harvard teaching and names Amherst
  as his last documented civilian employer before wartime service.
  Frederick D. Glidden earned income as the independent writer Luke
  Short. [His earlier reporting](https://illinoisauthors.org/php/getSpecificAuthor.php?uid=6252)
  is documented but the individual newspaper employers have not been verified.
- [Princeton graduation](https://www.ossreborn.com/files/OSS_Sum10_Final.pdf)
  and [Institute for Advanced Study membership](https://www.ias.edu/sites/default/files/library/page/DO.MEMBERS.html)
  are not employment. Edward Glassmeyer's Blyth & Co. presence is
  independently documented in 1946 only; the pre-OSS start is not
  established. Harold W. Glidden's institute membership is kept separate
  from his later wartime work and from Frederick D. Glidden's profile.
- The two Edward J. Glavin rows, E. F. Glavin, and the two William H.
  Glazier rows remain separate. The Julien E. Gleize Army identity
  match is dated November 1946, so its occupation code is withheld.

Page dispositions: 27 `needs_identity_review`, two `needs_temporal_review`,
nine `occupation_only_found`, four `requires_archival_review`, two
`documented_prewar_employer_found`, one `verified_employer_found`, and one
`completed`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1081_page171_bundle` reproduces
37 reviews, 12 claims, 12 affiliations, 43 claim-source links, 13 source
registrations and nine Army decisions. A second disposable replay inserted
no duplicate decisions. The continuation bundle SHA-256 is
`e5c4db3f0830adc7474db53a5d7496a26f0a88f3bc20a6fac7588920982bb05e`.
SQLite passed integrity and foreign-key checks. No authenticated Catalog
request or physical personnel-file review was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,850 of 23,935 | 78.7550% |
| People with a verified affiliation | 1,325 of 23,935 | 5.5358% |
| People with a verified employer or self-employment finding | 588 of 23,935 | 2.4567% |
| People assessed for archival follow-up | 17,694 of 23,935 | 73.9252% |

There are 5,085 unstarted profiles, 1,260 in progress, 10,715 requiring
archival review, 34,230 logged attempts, 8,809 citation registrations,
and 5,020 distinct source documents. There are 713 possible duplicate
groups and 603 conflict profiles. Claim counts: 2,064 confirmed, 5,843
high, 3,637 medium, 288 low, 487 conflicting, and two unresolved.
Assessment for archival follow-up does not mean the file was examined.

## Local validation

- The public projection contains 23,935 profiles, 1,501 organizations,
  5,290 affiliations, 12,026 claims and 7,478 source registrations.
  All 67 public data assets verified (150,267,364 bytes), manifest
  SHA-256 `dabf8d21664cc4477a41afc0e0426bec2d4ae726b78145dc1decb4665ea35a91`.
- All 262 Python tests and the automated 200-profile audit passed.
  The profile audit does not infer gender from names.
- The production build and all 84 browser checks passed, including 30
  accessibility checks at three screen sizes. All internal links resolved
  across 25,494 HTML pages; 52,912 external URLs were inventoried, not all
  requested live.
- The public identifier audit found zero unexpected full-identifier
  matches across 25,566 artifacts, 12,926 protected values, and 120
  formatting variants.

## Publication

[GitHub Pages deployment 46250617063](https://github.com/therealjameswilson/before-oss/actions/runs/46250617063)
succeeded for `8e439525e68cd481417f6d4b16ec771af6c4eb49`. Live verification
compared all 67 assets by hash and checked eight core routes, 50 source
register pages, and all 44 newly reviewed profiles. The independent
[Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46250616993)
passed. See the [pinned published coverage](https://github.com/therealjameswilson/before-oss/blob/8e439525e68cd481417f6d4b16ec771af6c4eb49/reports/research_coverage.md)
and the separate [Batch 1082 working checkpoint](research_batch_1082_opening.md).
