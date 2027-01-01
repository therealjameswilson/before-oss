# Batch 1604 public-site verification

December 13, 2026. Built from the audited Box 864 checkpoint for GitHub Pages under `/before-oss/`. This build was tested locally; it was not deployed.

- 48 focused Python tests passed, including evidence-gate regressions. A pre-existing unclosed-SQLite warning in another test did not affect the result. All seven structural checks passed in a stratified sample of 200 profiles.
- Astro/TypeScript checks passed and the build generated 26,546 pages. The snapshot check verified 23,930 static profiles across 26 shards and 11 stable former profile routes.
- All internal links resolved. The checker inventoried 65,281 unique external URLs; this was not a full live external link check.
- Twelve browser tests passed across phone, tablet, and desktop. They cover both recent batches, including correctly withholding the candidate Queens College employment, distinguishing Theodore Zissu's wartime business affiliation from an employer and from Jean's profile, keeping Trojan Powder out of the Oil Companies category, and not treating Kellogg as Zinn's employer.
- Five targeted desktop axe tests passed without serious or critical violations: home, directory, Oil Companies, a person profile, and methodology.
- The manifest verified 67 entries (222,089,993 bytes); SHA-256 `fedfdf44d5f7a91bd9469c5912aff7641210db676993d443a9efaf02a1eb93ca`. The assembled static site contains 69 public data assets. The identifier scans found zero unexpected complete private identifiers in the evidence bundle, the 69 public data assets, or the 26,617 production artifacts.

The [live Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/) returned HTTP 200. The [live statistics](https://therealjameswilson.github.io/before-oss/data/stats.json) still reported 858 verified employers and 2,415 verified affiliations, compared with 871 and 2,443 in the local build. Only the previous build's reproducible temporary HTML tree was removed to free space; the prior and new databases, evidence, and reports were retained.
