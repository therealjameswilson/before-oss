# Production build and data QA: Box 854

The independent replay and export input matched **10** stable SQLite
tables. The **29** new attempts were confined to Box 854. All **7**
structural checks of the stratified **200-profile** audit passed;
these checks establish data integrity, not every historic conclusion.

Two independent public exports were byte-identical. The snapshot passed
verification of all **67** manifest assets,
totaling **220,876,666** bytes. Manifest SHA-256:
`68de5a8923c0bf789b5484169669e9a3f3a78b40f40abde2db038fdd1f530944`.

The production build reported **0** type-check errors, warnings, or
hints and generated **26,523** pages at the `/before-oss/` base path.
The route checker matched **23,930** static person profiles in **26**
public shards and **11** former-profile redirects. All internal links
resolved. **65,170** external URLs were inventoried, not exhaustively
checked live. The built-site privacy scan covered **26,594** artifacts,
**12,927** protected identifiers and **121** formatted variants, with
**zero** unexpected matches. No unexpected identifier was found in
the tracked evidence bundle.

All **6** focused Python and **9** targeted Playwright tests passed.
The browser cases on desktop, phone, and tablet verify Edwin Wright's
qualified employment and student roles, Mundy's unresolved Army
conflict, and direct routes for both distinct Robert G. Wright profiles.

No GitHub Pages deployment was made. A fresh public HTTPS check matched
the [Box 840 release manifest](release_batch_1578_live.md), and both the
homepage and the Oil Companies page returned HTTP 200.
