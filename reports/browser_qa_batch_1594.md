# Production build and data QA: Box 855

- SQLite integrity and foreign-key checks passed. The independent import
  and the export input matched **10** stable tables, and changes to
  profiles and claims stayed in Box 855. A repeated import did not add
  attempts. All **7** structural checks of the **200-profile** audit passed.
- Two independent public snapshots were byte-identical. The manifest
  verified **67** assets totaling **220,975,968** bytes. SHA-256:
  `ac04bb5932b4b7de5f2e6a38693138970475f3af226e1709f4bc6a39a5626bc8`.
- The production build at `/before-oss/` had **0** type-check errors,
  warnings or hints. It generated **26,525** pages and matched **23,930**
  static profiles in **26** public shards and **11** former-profile
  routes. Every internal link resolved; **65,176** external URLs were
  inventoried, not individually checked live.
- The built site passed the scan of **26,596** artifacts for **12,927**
  protected identifiers and **121** formatted variants: **0** unexpected
  matches. The source evidence bundle also passed a separate scan.
- **16** focused Python tests and **9** new browser cases passed. The
  desktop, phone and tablet cases check Wright's distinct institutions,
  Wuchinich's dated employer, the separate Wronski filings and
  Wuorinen's not-proven transfer. Four desktop axe checks (directory,
  Oil Companies, person and methodology) found no serious or critical
  violations.

No deployment was made. The public home and Oil Companies pages both
returned HTTP 200, and the live manifest still matches the
[Box 840 release](release_batch_1578_live.md).
