# Batch 1223: Roland E. Dulin and page 127 documentary review

This checkpoint records **14** first-time source inspections and two
cited findings (one high confidence, one medium). It preserves all
printed rows and separate identities. No physical personnel file was
reviewed.

- **Immediate prior affiliation:** Eugene Warner's [October 1945 OSS
  history](https://psywarorg.substack.com/p/oss-morale-operations-operational),
  in a public transcription, states that Roland Dulin came to Morale
  Operations from the Office of War Information in Cairo in the first
  week of June 1944. A [contemporary OSS record](https://www.weihsien-paintings.org/NormanCliff/history/DOCUMENTS/NormanCliffDocuments%28WEB%29.pdf#page=63)
  identifies him in China in 1945, and [published archival citations](https://prj-m20th.w.waseda.jp/yamamoto/profile/books/book02_05/content.htm)
  give his middle initial in reports he authored there. The Cairo
  posting is classified as a government assignment, not a last civilian
  employer. The Cairo title, precise effective date and any earlier OSS
  service remain unverified.
- **Earlier qualified employer:** The [Alien Property Custodian's
  annual report](https://www.govinfo.gov/content/pkg/SERIALSET-08558_00_00-010-0094-0000/pdf/SERIALSET-08558_00_00-010-0094-0000.pdf#page=8),
  printed p. 2, lists a salaried Roland E. Dulin in 1925. The exact
  initialized name is encouraging, but the entry does not give an
  independent personal identifier. This is not counted as a verified
  named employer or marked as immediate or last civilian employment.
  The 1930 newspaper-reporter lead remains unverified until the
  original population schedule can be read.
- **Separate holds:** A [Klamath Falls newspaper](https://oregonnews.uoregon.edu/lccn/sn99063813/1942-09-09/ed-1/seq-7/)
  names Earl Dumm at Klamath Moulding Company in 1942; the identity link
  to the index still needs independent evidence. The Cornell alumni
  notice of a 1938 doctorate for Reid B. Duncan is an identity
  lead, not evidence of either a commission or a university job. Robert
  Dunev is independently identifiable in the wartime Spain station;
  the businesses found in the review are postwar and were not assigned
  as earlier roles. The remaining case notes record incompatible names,
  unverified variants, and specific physical-file questions.

| Measure | Working checkpoint |
| --- | ---: |
| Index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with a documented source inspection | 23,038 |
| Profiles lacking a first documented inspection | 895 |
| Of those, on page 127 | 15 |
| Profiles with verified named employers | 759 |
| Profiles with verified pre-OSS affiliations or status | 1,862 |
| Profiles assessed for archival follow-up | 23,094 |

The [coverage report](research_coverage.md) gives claim-confidence and
disposition totals. An attempted profile or a first inspection is not a
completed prehistory. The evidence import preserved 14 individual source
reviews and added nine claim-to-source links. Database integrity and
foreign-key checks passed, and no protected service fields for page 127
appear in the evidence bundle. All **854** Python tests passed; the run
emitted non-failing SQLite connection resource warnings.

The [Batch 1220 release](release_batch_1220.md) remains the latest verified
site deployment. Resume from this checkpoint with the remaining 15
page 127 gaps. For Dulin, obtain the first appointment and Cairo job
details from the box 203 file and Office of War Information records
(RG 208).

With the private Batch 1223 checkpoint as `CHECKPOINT`, list the next
15 cases with:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 127 --limit 15
```
