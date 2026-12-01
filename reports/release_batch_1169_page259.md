# Batch 1169: page 259 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live at
`539516f8900b3a3e245139595f62855a95af82ee`. The
[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46541843974)
passed. Independent verification checked **67** data assets
(**168,980,304** bytes), **8** core routes including the
[Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/),
**62** source-register pages, and **46** profiles covering all **46**
printed page 259 rows. Manifest SHA-256:
`e373933ad22dececaf82360e032d4c4736665f9828574e9569de7e5c684a7145`.

The live [page 259 release](research_batch_1169_page259_closeout.md) has
**23,978 / 23,978** printed rows, **22,649 / 23,933** profiles with a
documented attempt, **713** verified named employers, **1,701** verified
affiliations, and **21,409** assessed for archival follow-up. **1,284** await
a first attempt on this release.

Locally, **718** Python tests and **81** browser checks passed, including
**30** axe checks. SQLite integrity and foreign keys passed, as did the
stratified **200-profile** audit. All **23,933** static profiles matched the
snapshot. Internal links resolved across **25,804** HTML files. **54,127**
external URLs were inventoried, not all probed. No unexpected full protected
identifier appeared in **25,876** artifacts. The
[hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/46541844141)
is separate from the successful deployment.
