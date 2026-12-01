# Batch 1173: page 263 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live at
`c6d05f11dcc49d04da90eea3fb37863f8743f634`. The
[Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46552177230)
passed. Independent verification matched **67** assets (**170,064,221 bytes**),
**8** core routes, **63** source-register pages and **46** direct profiles
for all **46** page 263 rows. Manifest:
`ef2e8596fbc2158be953a226b79cd4e6d24b971d0e79d945b707ed6deb726b5b`.

The [closeout](research_batch_1173_page263_closeout.md) records **45** first
reviews and **23** cited claims. Validation passed: **718** Python tests,
**78** browser checks including **30** axe checks, SQLite integrity and the
**200-profile** audit. Internal links resolve within all **25,834** pages;
**54,228** unique external URLs were inventoried, not all fetched.
The public-identifier audit found no unexpected full service number in
**25,906** artifacts.

The local Astro build generated all routes. Low local disk space prevented
the standard copied-asset step from finishing locally; a temporary
same-byte asset tree passed the local manifest, browser and link tests.
The standard GitHub Pages build and deploy both passed.
