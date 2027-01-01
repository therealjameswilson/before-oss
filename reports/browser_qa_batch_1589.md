# Export and browser QA: Box 850 and verified Catalog descriptions

The Box 850 evidence replay matched **10** stable tables and confirmed that
exactly **38** additional attempts were confined to the cohort. The later
Catalog-only import was compared across **19** stable tables. It changed
**8,239** locator fields and recorded independent locator provenance for
**8,255** profiles including 16 already matching. No other research data or
file-review flags changed. All seven checks of the 200-profile audit passed.

Two independent site exports from immutable copies were byte-identical.
The production build generated **26,517** pages at the `/before-oss/`
project base path with no Astro or TypeScript diagnostics. The route audit
matched **23,930** person profiles in **26** shards and **11** former
profile routes. All internal links resolved. The checker inventoried
**65,150** distinct external URLs; this was not an exhaustive live scan.

All **67** manifest assets verified, totaling **220,721,455** bytes.
The manifest SHA-256 is
`264d82a8495fd415f1d6ca7bb899d4c0002aa53576bbba29344629d68f082a4f`.
The redaction check covered **26,589** artifacts, **12,927** protected
identifiers and **121** formatted variants, with **zero** unexpected matches.

All **78** release browser tests passed. They include **30** axe checks with
no serious or critical violations and **9** runs of the new regressions
across desktop, phone and tablet. The **8** new Python tests passed in
focused runs. The full Python suite was not reverified in this checkpoint:
test discovery continued to read existing modules slowly, and the runs had
not reached a full-suite result by handoff.

No deployment was made. The public manifest still matches the
[Box 840 release](release_batch_1578_live.md), and the homepage and Oil
Companies page each returned HTTP 200.
