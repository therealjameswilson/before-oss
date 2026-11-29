# Batch 1105 — page 195 Army and namesake review

Thirteen additional filings have individually saved first reviews.
The [official Army bulk file](https://catalog.archives.gov/id/1263923)
was checked across all 9,200,232 records for the eight eligible page
195 fields. Seven returned a same-name record. One of those belongs to
the previously researched Chauncy D. Harris; his existing claims were
left unchanged. The six remaining comparisons received five accepted
identity decisions and one probable decision for the shared field.
An accepted identity does not establish the order of Army and OSS service.

- **Homer A. Harrison:** the March 12, 1942 Army record reports a
  machine-shop work category, not a named employer or specific shop.
  It predates [the creation of OSS in June 1942](https://www.archives.gov/research/guide-fed-records/groups/226.html).
- **Gust J. Harris, Michael H. Harris and Robert L. Harris:** the
  [Army's contemporary code lists](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
  identify shoe repair outside a factory, student status, and a grouped
  driving category respectively. Each observation is dated and linked
  to its own nonshared field. None establishes a named employer, job
  tenure, a particular school, or the sequence relative to OSS. These
  will be qualified in public profiles and excluded from default
  verified pre-OSS affiliation counts.
- **Glen Harris and Stephen H. Harrington:** September 1945 records
  do not establish an earlier civilian role. Stephen’s protected field
  also appears on a separate Simon C. Harrington filing. The
  [Minnesota Historical Society finding aid](https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01329.html)
  documents a similarly named person's printing and wartime production
  career, not an independent linkage. Neither career is attributed,
  and neither Simon filing was merged. **Harold R. Harris** had no
  Army bulk-file hit; that does not exclude military service.
- **Holton E. Harris:** the [Georgia Tech roster](https://repository.gatech.edu/server/api/core/bitstreams/0395600d-e909-42ed-9bad-ca176ace159c/content)
  and [obituary](https://dailyvoice.com/article/holton-harris-92-westport-resident/)
  identify a plausible candidate, but provide no bridge to the index
  field or OSS assignment. The civilian firms in the obituary follow
  wartime service and do not supply a pre-OSS employer.
- **The Dorothy and John filings:** the two Dorothy Harris initials
  remain distinct. John O. Harris and John Otto Harris also remain
  separately indexed. A same-name wartime directory stub is not an
  independently corroborated military record. A same-name Ted Harris
  memoir is not attributed to the indexed Ted Harris.

| Working measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 | 100.0000% |
| People with a saved attempt | 19,911 / 23,934 | 83.1913% |
| People with a verified named employer | 617 / 23,934 | 2.5779% |
| People with a verified affiliation | 1,395 / 23,934 | 5.8285% |
| People assessed for archival follow-up | 18,708 / 23,934 | 78.1650% |

There are 35,296 attempts, 714 possible duplicate groups, 617 conflict
signals, and 9,401 source registrations covering 5,424 distinct
documents. All claim types: 2,075 confirmed, 5,975 high, 3,937 medium,
386 low, 504 conflicting, and five unresolved. An archival assessment
does not mean the file was examined.

Page 195 has 18 of 46 filings with a saved first review: three verified
employer statuses, four occupation/student statuses, nine needing identity
review, one needing chronology review, and one needing archival
examination. 28 still await a first review on the page; 4,023 await one
across the index.

Both bundles and the decision file replayed without creating duplicate
rows. SQLite integrity and foreign keys passed. Only mutable identity
review metadata changed on five source records; all printed index
values and parser fields remained unchanged. Six saved statuses were
refreshed for clean replays without altering prior attempts or
candidate records. The isolated public export verified the
qualified timing badges, the unadvanced employer count, and the
withheld late and unresolved comparisons. All 440 Python tests passed.
There was no authenticated Catalog request and no deployment of this
checkpoint. The live manifest still matches Batch 1104.

- Army bundle SHA-256: `5d5b2e81fbc85eda2dbb0e7dfd0f613a71430a8111740417904166382fdbe26b`.
- Namesake bundle SHA-256: `2b5337f473f8aae06dab86eaa089a61acea412ee7414908862e5b6b39ebee9bd`.
- Private continuation: `research/backups/batch1105-page195-army-names.sqlite` in the active checkout.
