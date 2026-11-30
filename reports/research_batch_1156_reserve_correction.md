# Batch 1156 — Reserve-card correction

The previously published identity notes for **Joseph C. Kelley**
(printed p. 245, row 2, Box 397) and **John F. Kellogg** (row 13
in the same box) interpreted the birth-year field as if both
Army records used the regular enlistment format. The Army
technical documentation [PDF images 45–46](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf#page=46)
explains that an Enlisted Reserve Corps punch in column 80
shifts the nativity, birth-year, and occupation fields. Both
exact-field hits are Reserve cards.

The layout-aware check removes the apparent birth-year anomalies.
Four Army entries still agree with each initialized name.
Rochester's 1943 roster names a major, whereas the OSS index
gives Kellogg as a corporal. The available records do not
establish a link that would justify attributing that roster or
either Army civilian category. Neither profile was promoted.

The correction reuses the original attempt identifiers and
appends two explicit candidate-review decisions. It creates **no
new attempts or claims**. The earlier evidence bundle is retained
as an audit trail and superseded by the later numbered correction.
The layout-aware diagnostic is opt-in and its nativity and
birth-year codes are not exported to the public site.

This correction release also includes the
[1936 Kemenyffy cinematography credit](research_batch_1156_page246_opening.md)
as a professional affiliation, not as named employment. Its
snapshot preserves **23,978** printed source rows, with **22,061**
of **23,933** active profiles having a saved attempt (**92.1782%**),
**688** verified named employers, **1,611** verified affiliations,
and **20,808** assessed for archival follow-up. **1,872** still
await a first review. The two corrections did not change any
coverage count.

The [Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46491108031)
was verified at `52bcb50f529018a6cd5dfcb8c934c7fac51d964b`: **67**
published assets, **8** core routes, **60** source-register pages,
and **47** direct profiles matched. Local checks passed **676** Python
and **81** browser tests, including **30** accessibility checks.
The subsequent [page 246 review](research_batch_1156_page246_army.md)
also corrects four historical Army dates.
