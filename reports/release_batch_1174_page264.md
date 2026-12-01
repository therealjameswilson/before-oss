# Batch 1174: page 264 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live at
`d92b2e0877241feb3201d98e708809800349d2d2`. The
[production build and Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46557794130)
passed. Independent verification matched **67** assets (**170,201,169 bytes**),
**8** core routes, **63** source-register pages and **46** direct profiles
for all **46** page 264 rows. Manifest:
`6c1d341d21ec2683e0a42a91247522b6f932aa66605770a27f8001e0c8e522dc`.

The [closeout](research_batch_1174_page264_closeout.md) records **44** first
reviews and **14** cited claims. The standard local production build passed
and generated **25,835** pages. All **718** Python tests and **78** browser
checks (including **30** axe checks) passed, along with the **200-profile**
audit and SQLite integrity and foreign-key checks. The link check found no
broken internal links and inventoried **54,232** external URLs; those
external URLs were not all fetched. The public identifier check found no
unexpected protected identifier in **25,907** artifacts. See the
[separate hosted test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46557793818).
