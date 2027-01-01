# Production build and data QA: Box 857

- SQLite integrity and foreign-key checks passed. Independent import
  and export input matched **10** stable tables. Research and claim
  changes were confined to Box 857; repeated import added no duplicate
  attempts. All **7** structural checks of the **200-profile** audit passed.
- Two independent public data exports were byte-identical. They verified
  **67** manifest assets totaling **221,118,854** bytes. Manifest SHA-256:
  `32a04fd96aae1379ae872601dc909a38fa270f16eed7bc394813e8a61013cf92`.
- The GitHub Pages-compatible build at `/before-oss/` produced
  **26,526** pages with **0** type-check errors, warnings or hints.
  **23,930** direct profiles in **26** shards and **11** former-profile
  redirects were verified. All internal links resolved. **65,188**
  external URLs were inventoried, not individually checked live.
- The built site scan covered **26,597** artifacts, **12,927** protected
  identifiers and **121** formatted variants. The build and the evidence
  bundle contained **zero** unexpected matches. The previous fix still
  excludes collection IDs from individual personnel-file links.
- **35** focused Python tests, **9** browser cases, and **4** targeted
  desktop axe checks passed. The browser cases used desktop, phone
  and tablet layouts to verify Yarrow's chronology, Yavis's probable
  identification, and the separate non-payroll roles of Yamazaki and
  Yamamoto.

The checkout's cloud-synced files stalled during this pass, so the
export and tests used a local copy reconstructed from the verified
Git objects and including the previous Catalog link correction.
The new evidence, reports and audited SQLite checkpoint are saved.

No deployment was made. The homepage and Oil Companies page returned
HTTP 200; the live manifest matches the [Box 840 release](release_batch_1578_live.md).
