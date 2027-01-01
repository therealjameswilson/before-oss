# Production build and data QA: Box 851

The independent evidence replay and export input matched across **10**
stable SQLite tables. The new research attempts were confined to the
**34** filings in Box 851. All **7** structural checks of the stratified
**200-profile** sample passed. This sample checks data integrity and public
projection, not the correctness of every historical interpretation.

Two independent public data exports from the immutable checkpoint were
byte-identical. All **67** manifest assets were verified, totaling
**220,736,466** bytes. Manifest SHA-256:
`c33167c9ca26ad2198bd7f842afe81c3162d2bb6e533d189762dd44447bf4220`.

The Astro production build reported **0** errors, warnings, or hints in
its type checks and built **26,517** HTML pages under the project base
path. The route checker matched **23,930** person profiles in **26**
public shards and **11** former-profile redirects. All internal links
resolved; **65,155** external URLs were inventoried, not exhaustively
fetched live. The built-site privacy scan covered **26,588** artifacts,
**12,927** protected identifiers and **121** formatted variants, with
**zero** unexpected matches. The tracked evidence bundle also passed
the protected-field scan.

The **9** focused Playwright checks passed across desktop, phone, and
tablet. They verify Wood's earlier employment and citations, the separate
file locator and conflict on Philip Wood's profile, and Woodard's
corrected student classification. The **14** focused Python tests passed.
Full Python discovery ran **1,948** tests successfully, with **1** skip.
Full release browser and accessibility coverage was last run against
the [Box 850 checkpoint](browser_qa_batch_1589.md).

No GitHub Pages deployment was made. A fresh public HTTPS check matched
the [Box 840 release manifest](release_batch_1578_live.md) and returned
HTTP 200 for the homepage and Oil Companies page.
