# Batch 1598 static-site and browser QA

December 13, 2026. Verified a local production build with GitHub Pages base `/before-oss/`.

- 46 focused Python tests passed, including reviewed evidence, provenance guards and public export/redaction.
- Build passed with 0 TypeScript errors and 0 warnings: 26,530 HTML routes.
- Profile check passed: 23,930 public profiles across 26 shards, plus 11 legacy profile routes.
- All internal links resolved. The scanner inventoried 65,210 distinct external URLs; this was not a live check of the entire external inventory. The newly cited evidence was inspected separately.
- 9 Box 859 browser checks passed across desktop, phone and tablet. Tested direct profile URLs, the distinct Victoria College, mission and student roles, the checked student category without a named school, and withholding false individual jacket links.
- 4 selected desktop axe checks passed without serious or critical violations (directory, representative profile, Oil Companies, methodology).
- Independent SQLite exports produced byte-identical public trees. All 67 manifest assets checked (221,315,319 bytes), manifest SHA-256 `96fcfb7c1ed1634d5097f9b43b6d49eaec5facc222478bad96c3d0b8ea6e1310`.
- Unexpected complete private identifier matches: 0 in the reviewed bundle, 0 in public exports, 0 in 26,601 production artifacts.

No deployment was made for this checkpoint. Fresh requests to the [site home](https://therealjameswilson.github.io/before-oss/) and [Oil Companies](https://therealjameswilson.github.io/before-oss/oil-companies/) returned HTTP 200. The live manifest remains the older release, SHA-256 `ddf307ebc5cdcd733194632c73eaa4289f5d9db5bebc38ed216b84cada125355`.
