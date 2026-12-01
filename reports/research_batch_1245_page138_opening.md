# Batch 1245: Page 138 opening

This checkpoint adds **27** first source inspections and **10** cited
findings (**4 high**, **6 medium**). It resolves 14 exact Army-field
candidate reviews: eight accepted as identity crosschecks, six rejected
because the name or middle information disagrees. No occupation is
assigned from those six collisions.

- **Allan Evans:** The [Medieval Academy entry](https://cdn.ymaws.com/www.medievalacademy.org/resource/resmgr/pdfs/maa_first-year_member_list.pdf#page=187)
  documents teaching at Harvard and subsequent research at the
  Huntington Library. A [1940 journal byline](https://doi.org/10.1093/ahr/45.3.618)
  independently locates him at Huntington, and a [June 1945 OSS
  memorandum](https://s3.amazonaws.com/cul-hydra/nur/nur01486/pdfs/nur01486.pdf#page=1)
  lists him in Research and Analysis. The Academy also documents his
  work editing *Speculum*, but does not confirm it was separately
  paid employment. Its May 1942 London date precedes the formal
  establishment of the OSS, and there is no precise earlier
  appointment or Huntington departure date. Neither job is labeled
  immediate or last.
- **Alan R. Eurich:** A [1936 QST notice](https://www.worldradiohistory.com/Archive-DX/QST/30s/QST-1936-11.pdf#page=51)
  and the corresponding call-book entry support a qualified report
  of a schooner radio-operator assignment. The notice does not prove
  he completed the voyage or had a paid employer; the OSS listing
  does not reproduce the call sign.
- **Military crosschecks:** [Army cards](https://catalog.archives.gov/id/1263923)
  document six distinct occupational categories with no employer
  named. The Jerry J. Estes match is dated January 1946 and not used
  as pre-OSS evidence. A [CIA biographical note](https://nsarchive.gwu.edu/sites/default/files/2025-10/part%202-ocr.pdf#page=151)
  corroborates Jacob D. Esterline’s wartime OSS service but does not
  establish his earlier work. The original still reads Jacob David.
- **Held leads:** The [AAG memorial](https://www.aag.org/memorial/edward-b-espenshade-jr/)
  identifies the geographer Edward B. Espenshade Jr.’s earlier work,
  but the index omits the suffix and his documented Army mapping
  assignments are not an OSS crosswalk. The original page reads
  Alexander Ezr Esway, Aspirant Mauri Escoute, and Etenne with
  an asterisk in lieu of the first name. Plausible outside records
  are not spelling corrections or employer matches. Two saved
  newspaper pages for John R. Eustace were inaccessible and did not
  count as inspected. No A1-224 personnel dossier was reviewed.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,522 / 23,933 |
| Remaining first inspections overall / on page 138 | 411 / 19 |
| Profiles with a verified named employer | 771 |
| Profiles with verified affiliation or status | 1,920 |
| Profiles assessed for archival follow-up | 23,541 |
| Citation records / unique source documents | 12,941 / 8,002 |

All 858 Python tests passed. The candidate import can be replayed
without duplicate decisions, and the evidence replay does not create
additional attempts or claims. See the [coverage report](research_coverage.md)
for the exact counts by status and confidence. This working checkpoint
was not built or deployed to the website.

With the private Batch 1245 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 138 --limit 46
```
