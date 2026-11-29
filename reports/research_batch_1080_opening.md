# Batch 1080 opening: page 170

Twelve first reviews were saved to SQLite on November 29, 2026
(America/New_York), ahead of the Batch 1079 public data. The group has
seven occupation-only findings, three requiring archival review, and
two requiring further identity review.

- **Marcello Girosi, row 23.** The [OSS roll list](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf)
  and [Simon Willmetts's archival study](https://edinburghuniversitypress.com/book-in-secrecy-s-shadow.html)
  corroborate Girosi's wartime identity. [Radio histories based on period
  guides](https://www.italradio.org/portale/index.php?func=display&module=Pages&pageid=11)
  and a [discussion of the original guide](https://www.radioascolto.com/gars/Radio%20Notizie%202012.pdf)
  support an earlier 1939 Italian-language program credit. The sources
  differ on call signs. No station owner, payroll employer, or immediate
  transfer is assigned.
- **Tor Gjesdal, row 35.** The [Norwegian government history](https://www.regjeringen.no/no/dep/smk/ansvarsomrader/forloperne/1946--nyere-tid/1948-Statsministeren-far-pressesjef/id759089/)
  and [national biographical dictionary](https://nbl.snl.no/Tor_Gjesdal)
  document journalism at *Arbeiderbladet* and subsequent service as a
  Norwegian press attaché in Washington. A [U.S. official register](https://www.justice.gov/nsd-fara/page/file/991971/dl?inline=)
  corroborates the historical name and national affiliation, not the relation
  to OSS. The identity and resulting affiliations are qualified as probable;
  the employer does not enter verified totals.
- **George G. Glamack, row 39.** NARA's roll list corroborates the exact
  first name, last name and middle initial. [UNC's 1940 roster](https://goheels.com/sports/football/roster/george-glamack/21082)
  and the [sports chronology](https://probasketballencyclopedia.com/player/george-glamack/)
  document college athletics, followed by the 1941–42 Akron Goodyear
  Wingfoots season. The [season roster](https://www.basketball-reference.com/nbl/teams/AGW/1942.html)
  supports the sports affiliation, not employment by the tire company.
  Great Lakes is independently attested in January 1943, but not assigned
  as the immediate predecessor.
- **Army and wartime roster checks.** Seven nonshared matches support
  limited enlistment-time occupation categories. A [1944 OSS roster](https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf),
  physical p. 17, independently corroborates John G. Glaros with the
  same protected field; that value is not reproduced. His Army record
  gives food-service work, not an employer. Ezra Glaser's broad
  professional category does not establish a specific occupation or
  employer; the 1941 Agriculture Department reference concerns somebody
  else. Frederick E. Glaser's Junior suffix remains uncorroborated. No
  occupation was assigned to either Glaser from those leads.

## Replay and coverage

- `python3 -m scripts.generate_batch1080_opening_bundle`, SHA-256
  `7b1dcc0b639c096ada2e75c8730ea5883268c92e685db11aabcce3f6f1d07616`.
- `python3 -m scripts.generate_batch1080_army_opening_bundle`, SHA-256
  `0335ee0a962d8d1ee5f600a57273c040888de949c0453687da14bb7a49415900`.
  Replay the latter with `research/army_review_decisions_2026-11-29_batch1080_opening.csv`.
  Eight comparisons were accepted and one was retained as plausible.

The hashes above are for the final Batch 1080 bundles. The release corrected
page-specific source metadata that had been inherited from an earlier batch.

The 12 first reviews add 12 affiliations and 12 claims. Both targeted
tests and the SQLite integrity and foreign-key checks passed. No
authenticated Catalog API call or physical personnel-file review was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,773 of 23,935 | 78.4333% |
| People with a verified affiliation | 1,318 of 23,935 | 5.5066% |
| People with a verified employer finding | 585 of 23,935 | 2.4441% |
| People assessed for archival follow-up | 17,623 of 23,935 | 73.6286% |

There are 5,162 unstarted profiles (33 on page 170), 1,261 in progress
and 10,708 requiring archival review. There are 34,152 logged attempts
and 8,781 source registrations across 5,001 distinct documents. Claim
confidence: 2,062 confirmed, 5,831 high, 3,625 medium, 288 low, 487
conflicting and two unresolved.
