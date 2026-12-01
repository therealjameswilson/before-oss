# Batch 1178: page 268 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `e3c274824ceea3afeafee030fd072a03d0a43f5d`.
The [GitHub Pages build and deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46567185237)
and [separate hosted tests](https://github.com/therealjameswilson/before-oss/actions/runs/46567185275)
passed. Independent verification matched **67 public assets**
(**170,912,251 bytes**), **8 core routes**, **63 source-register pages**
and **46 direct profiles** for page 268. Manifest SHA-256:
`fb82d07e52446a444bf11a1b04fdbe9933fe8eec3c21a2af667afb6a4f11023e`.

The [Oil Companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
responded, and a separate check verified that the previously affected live
profile did not contain either form of the protected field. The independent
local production scan found zero unexpected occurrences across **25,921**
artifacts, including the added patterns for potentially displaced identifiers.
This verification does not cover earlier commits or third-party copies.

The [page 268 closeout](research_batch_1178_page268_closeout.md) records
**45 first reviews** and **14 cited claims**. The production build generated
**25,849 pages**, with **23,933 direct personnel profiles**. All **727 Python
tests** and **78 browser checks**, including **30 axe checks**, passed locally.
The SQLite integrity and foreign-key checks and the **200-profile** structural
audit passed. Internal routes were checked. **54,279 external URLs** were
inventoried, not all fetched.
