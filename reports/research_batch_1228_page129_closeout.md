# Batch 1228: Page 129 closeout

The batch adds **30** first documented source inspections and one
corrective inspection. All **46** printed originals on page 129
now have linked source reviews. The batch added **four**
high-confidence findings, **28** citation records, and **27** newly
counted distinct documents. It did not examine any physical folders
or use the authenticated NARA API.

- **Charles B. Dyar:** an [October 1936 Treasury memorandum](https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-38-634610/content/fulltext/morgenthau-diaries-0049)
  records him as a **Special Employee of the Bureau of Narcotics**
  and proposes changing his designation in Paris. A
  [March 13, 1942 letter](https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-507-635087/content/fulltext/morgenthau-diaries-0729)
  names him as a Treasury employee and proposes accrediting him in
  Bern. [Independent research](https://theses.fr/2013BELF0010.pdf#page=199)
  places the same man with OSS in Bern. The date he entered OSS
  and whether Treasury duties overlapped remain open. An
  [earlier Treasury and Foreign Service namesake](https://afsa.org/sites/default/files/fsj-1930-10-october_0.pdf#page=25)
  died in 1930; his consular work was not attributed to this filing.
  No Treasury work was assigned to the separately indexed Isabel Dyar.
- **Wilmer C. Dutton Jr.** appears in [Dartmouth's January 1942 student coverage](https://archive.dartmouthalumnimagazine.com/article/1942/1/1/upperclass-officers)
  and its [February 1943 Army directory](https://archive.dartmouthalumnimagazine.com/article/1943/2/1/dartmouth-war-directory).
  A later [obituary](https://www.washingtonpost.com/archive/local/2009/03/12/chairman-of-urban-planning-agencies/c550cc8d-a5c7-4028-bc5d-4a274c762262/)
  identifies his OSS service. These sources support college and Army
  service, not employment by Dartmouth or a precise last Army unit.
  The earlier Cincinnati business lead was not attributed to him.
- **Albert Duryee:** the first printed filing has a distinct short
  protected field, not a blank field as the earlier attempt’s wording
  implied. The second filing’s comparison applies only to the second
  filing; both remain separate. The nearby **Alfred and Alfio D’Urso**
  filings likewise remain separate.
- **Ten LoC newspaper pointers** for John T. Durkin, John C. Dwyer,
  Michael T. Dwyer, and Harry J. Dyer could not be opened. No article
  was counted as read, rejected from the access failure, or used as
  evidence of a pre-OSS role.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Profiles with at least one documented source inspection | 23,141 |
| Profiles still lacking a first documented inspection | 792 |
| Inspection gaps on page 129 | 0 |
| Inspection gaps on page 130 | 45 |
| Profiles with verified named employers | 762 |
| Profiles with verified affiliations or status | 1,874 |
| Profiles assessed for archival follow-up | 23,186 |

The [coverage report](research_coverage.md) gives the full status and
confidence breakdown. All **854** Python tests, SQLite integrity and
foreign-key checks, and the protected-field scan passed. The website
was not rebuilt or deployed. A first inspection is not a completed
biography or a review of the personnel folder.

Resume with the private Batch 1228 database as `CHECKPOINT`:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 130 --limit 45
```

The pinned page 130 Army scan yielded hits for **16** of **18**
exact fields and **one** of four comparison-only padded fields.
These are leads, not accepted identities or completed inspections.
