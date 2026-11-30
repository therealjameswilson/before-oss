# Batch 1164: page 254 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live at
`079c4cd4382a52e9a2b4b4ad63f96f0a3419988b`. The
[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46526127273)
passed. Independent verification checked **67** generated assets
(**167,377,741** bytes), **8** core routes including the
[Oil Companies directory](https://therealjameswilson.github.io/before-oss/oil-companies/),
**61** source-register pages and **46** direct profiles on printed p. 254.
The manifest SHA-256 is
`f24745c0e15beff467707854a6fdb89dc9dc71e1329f21fc7d0e35b9c8d05fee`.

The [page 254 closeout](research_batch_1164_page254_closeout.md) gives
the historical outcomes and explains the Knox/Kohn alias treatment. Its
coverage figures match the published release: **23,978 / 23,978** printed
rows preserved; **22,423 / 23,933** profiles with a documented attempt;
**701** verified named employers; **1,656** verified affiliations;
**21,196** assessed for archival follow-up; **1,510** without a first
attempt.

Local QA passed **709** Python tests, a **200-profile** audit, SQLite
integrity and foreign-key checks and **81** browser checks (including **30**
axe accessibility checks). All **23,933** direct static profiles matched
the public snapshot. Internal links resolved across **25,763** HTML files;
**54,006** external URLs were inventoried, not individually probed. No
unexpected complete protected identifiers were found in **25,835** files.
The [separate hosted test run](https://github.com/therealjameswilson/before-oss/actions/runs/46526127132)
is tracked separately from the verified deployment.
