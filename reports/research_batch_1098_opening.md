# Batch 1098 opening: index page 188

Six first dispositions were saved on November 29, 2026: rows 5, 8, 10, 18,
20 and 21. This checkpoint left 40 first reviews on the page and is now
included in the [page 188 release snapshot](release_batch_1098.md).

- The [44th Infantry Division order](https://worldwartwoveterans.org/wp-content/uploads/2024/10/44th-INFANTRY-DIVISION-General-Order-Part-2-of-5.pdf)
  identifies Samuel Haiduc by exact name and protected-field agreement.
  The earlier Army code covers operation of cranes, derricks, hoists or
  shovels broadly. The order supplies wartime identity context, not an
  immediate pre-OSS unit or prior employer.
- The [Eisenhower Library finding aid](https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Video%20Oral%20History%20WWII%20finding%20aid.pdf),
  EL-VOH-WWII-105, identifies Fima Haimson, lists Fort Monmouth and names
  his OSS Detachment 101 wartime service. The guide is not a transcript.
  His earlier Army entry records general office clerical work, not an
  employer. Request the interview or typed reminiscences and Box 304
  before assigning a more specific workplace or military sequence.
- John W. Halderman's Army record supports the lawyer-or-judge category.
  The [December 1934 Oregon alumni magazine](https://scholarsbank.uoregon.edu//bitstreams/664abd5b-5900-43e5-af44-f166d47717ec/download)
  supplies a dated Astoria legal practice lead. Its connection to the
  indexed person, formal firm name, and employment terms still need
  independent corroboration. It is not published as his job.
- Clarence J. Haight and Johnny E. Hajek have dated occupational
  categories without a particular financial institution or farm. The
  Austin B. Hale comparison conflicts on a given-name field; neither its
  code nor an uninitialed real-estate listing is assigned to Hale.

Dispositions: five `occupation_only_found`, one `conflicting_sources`.
`python3 -m scripts.generate_batch1098_page188_opening` reproducibly
produces six attempts, five affiliations, seven claims and 29 claim-source
links. Repeat import retained six distinct attempts and five accepted plus
one conflicting Army decisions. Main SQLite and replay checks passed and all
366 Python tests passed. No authenticated Catalog requests were made.

- Evidence SHA-256: `7bfa45fddd8f162c3d55d72339238a20ec61b0d2afe187abdda73988e5b2f4db`.
- Decision CSV SHA-256: `0f9eb8db3bf69bcc40e2e1afd5f5c64cdb2d3e53ea0da57aa407cc13ff9ac853`.

Working database: 23,978 printed rows linked, 23,935 active people, 19,582
attempted (81.8132%), 1,360 with verified affiliations (5.6821%), 602 with
verified employers (2.5151%) and 18,401 assessed for archival follow-up
(76.8790%). There are 4,353 first reviews remaining, 1,259 in progress and
10,887 requiring archival review. Overall: 34,964 attempts, 9,113 source
registrations, 5,194 distinct documents, 713 possible duplicate groups and
617 conflict profiles. Claims: 2,073 confirmed, 5,915 high, 3,847 medium,
306 low, 501 conflicting and two unresolved.

Next: continue the other 40 page 188 reviews. Prioritize the Edward W. Haines
comparison with a displaced surname character, French archival records for
Émile Hainault without merging the Hainaut candidate, and the career and
service chronology of John W. Halderman.
