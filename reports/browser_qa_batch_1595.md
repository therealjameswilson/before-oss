# Production build and data QA: Box 856

- Independent SQLite import and read-only export input matched **10** stable
  tables. Integrity and foreign-key checks passed, research changes were
  confined to Box 856, and repeated import did not duplicate attempts.
  All **7** structural checks of the **200-profile** audit passed.
- Independent public exports were byte-identical. The manifest verified
  **67** assets totaling **221,028,113** bytes. Manifest SHA-256:
  `da1a1964b91df997f65811b9470cabf9b695dc92033fe7b05cd25c4483c62136`.
- The catalog-link comparison checked all **23,930** profiles. It removed
  **100** Army collection pointers and **7** non-NAID references from the
  individual-file field, and preserved **8,265** remaining pointers. The
  legacy values are retained in SQLite, not presented as item links.
- The production build at `/before-oss/` generated **26,526** HTML
  pages with **0** type errors, warnings or hints. The route checker
  matched **23,930** profiles in **26** shards and **11** former-profile
  routes. All internal links resolved; **65,180** external URLs were
  inventoried, not individually checked live.
- The privacy check covered **26,597** built artifacts, **12,927** private
  identifiers and **121** formatted variants. It found **zero** unexpected
  matches. The evidence bundle passed an independent scan.
- **37** focused Python tests and **9** desktop, phone and tablet browser
  tests passed. The cases verify separate dataset and individual links,
  Yamamoto's cited identity lead, and Yahanda's business and Gila roles.
  Four desktop axe checks reported no serious or critical violations.

No deployment was made. The existing homepage and Oil Companies page
both returned HTTP 200 and the live manifest still matches the
[Box 840 release](release_batch_1578_live.md).
