# Batch 1097 focused checkpoint: page 187

Seven distinct first reviews were saved on November 29, 2026: printed rows
2, 10, 16, 32, 37, 41 and 44. With six opening reviews and one previously
resolved employer case, 14 of the page's 46 filings now have a saved outcome;
32 still awaited first review at the time. No rows or people were merged.
The checkpoint is included in the [page 187 release snapshot](release_batch_1097.md).

- [Gideon Hadary’s Senate staff entry, printed p. 2677](https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=70)
  dates his earlier National Affairs Council research consultancy (May 1940 to
  June 1943), his last documented civilian employment at the U.S. Department
  of Agriculture (June 1943 to November 1944) and the Army-to-OSS pathway in
  Cairo beginning November 1944. The [1945 journal editor’s note](https://journals.sagepub.com/doi/10.1177/002224294501000204)
  corroborates the agricultural economist job and names the Office of Distribution,
  War Food Administration. The two dated Army entries agree on
  the exact name and nonshared protected field but have different grade codes;
  they do not establish a rank chronology or exact OSS attachment day. A
  university fellowship remains a lead until its appointment and terms are checked.
- [The July 1944 OSS order](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT_0060.pdf#page=1)
  confirms Nicu T. Hagigogu’s identity and sergeant grade by exact name and
  protected-field agreement. His matched 1942 Army civilian category is manager
  or official, not elsewhere classified. Neither document names a prior employer
  or establishes the first assignment to OSS. The roster OCR was accessible,
  but neither the direct PDF fetch nor the render endpoint supplied an image.
- Harold R. Hagan’s nonshared Army field supports the entry’s draftsman
  classification without identifying a company. The later historical research
  describing Karl Victor Hagen as a brokerage clerk is qualified evidence for
  an occupation, not employment by his family’s bank. Richard Mayer Haber’s
  1941 thesis citation is a private identity lead, not a job or linked education.
- The Julius Hader/Mader, Juliuso comparator and the Hagop T. Hagopian/Jack
  Torosky shared-field comparison are recorded as conflicts; their Army codes
  and names are not assigned as occupations or public name variants.

Dispositions: one `verified_employer_found`, three `occupation_only_found`,
one `needs_identity_review` and two `conflicting_sources`.

`python3 -m scripts.generate_batch1097_page187_followup` reproduces seven
attempts, six affiliations, 10 claims, 28 claim-source links, 10 source
registrations, and six companion Army decisions. Repeated imports retained
one attempt per person and four accepted plus two conflicting decisions.
The primary database and replay agree on project counts; SQLite integrity and
foreign keys passed. All 360 Python tests passed. No authenticated Catalog calls
or physical personnel-file examination were part of the checkpoint.

- Evidence SHA-256: `7a13359ef7532bcc981fc6d6c6955d13587a7850471b681ac29d94dedbb455a8`.
- Decision CSV SHA-256: `44b2f1040d831e17cb2b8acadb565de10c9cc18b4aa32d32ce012e64f5b4961d`.

| Working database measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,544 of 23,935 | 81.6545% |
| People with verified affiliations | 1,358 of 23,935 | 5.6737% |
| People with verified employer or self-employment evidence | 601 of 23,935 | 2.5110% |
| People assessed for archival follow-up | 18,363 of 23,935 | 76.7203% |

4,391 people still await first review, 1,259 are in progress, and 10,877
require archival examination. Total: 34,926 attempts, 9,087 source registrations,
5,176 distinct source documents, 713 possible duplicate groups and 616 conflict
profiles. Claim counts: 2,073 confirmed, 5,912 high, 3,834 medium, 304 low,
500 conflicting, and two unresolved. Archival assessment is not file examination.

Next: resume the 32 remaining page 187 reviews, including the two Haensel
filings, the Hagio literal/alternate given-name searches, and the other dated
Army comparators. Check the photographed University of Wisconsin appointment
before adding any university affiliation to Hadary’s record.
