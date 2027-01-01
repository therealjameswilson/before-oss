# Production build and data QA: Box 853

The independent evidence replay and export input matched across **10**
stable SQLite tables. The **31** new research attempts were confined to
Box 853. All **7** structural checks of the stratified **200-profile**
audit passed; those checks establish integrity and public projection,
not every historical conclusion.

Two independent public exports were byte-identical. The snapshot
passed verifications for all **67** manifest assets,
totaling **220,819,543** bytes. Manifest SHA-256:
`99cc681886e4da7bb0011945ee572d38b9121db1189099f029cfd3accb556d39`.

The production build had **0** type-check errors, warnings, or hints
and generated **26,521** static pages at the `/before-oss/` base path.
The route check matched **23,930** static person profiles in **26**
public shards and **11** former-profile redirects. All internal links
resolved; **65,164** external URLs were inventoried, not exhaustively
fetched live. The built-site privacy scan covered **26,592** artifacts,
**12,927** protected identifiers and **121** formatted variants, with
**zero** unexpected matches. The evidence bundle passed the same
protected-field check.

All **6** focused Python tests and **9** targeted Playwright tests
passed. The new browser checks covered Woolverton, Workum, and Wrachford
on desktop, phone, and tablet.

No GitHub Pages deployment was made. A fresh public HTTPS check
matched the [Box 840 release manifest](release_batch_1578_live.md)
and returned HTTP 200 for the homepage and Oil Companies page.
