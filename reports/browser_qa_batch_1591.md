# Production build and data QA: Box 852

The independent evidence replay and export input matched across **10**
stable SQLite tables. The **32** research attempts were confined to
Box 852. All **7** checks of the stratified **200-profile** structural
sample passed. This checks integrity and public projection, not every
historical interpretation.

Two independently staged public data exports were byte-identical.
All **67** manifest assets verified, totaling **220,794,294** bytes.
Manifest SHA-256:
`b43d3023e5ae23004ef26bf59f35f04d9407ba8ab4492865644c2cb8f30539b9`.

The production build had **0** type-check errors, warnings, or hints
and generated **26,520** static pages at the `/before-oss/` base path.
The route checker matched **23,930** person profiles in **26** shards
and **11** former-profile redirects. All internal links resolved;
**65,161** external links were inventoried, not exhaustively fetched
live. The built-site privacy scan covered **26,591** artifacts,
**12,927** protected identifiers and **121** formatted variants, with
**zero** unexpected matches. The tracked evidence bundle also passed.

All **6** focused Python evidence tests and **9** targeted Playwright
checks passed. The browser checks covered each of the three revised
profiles on desktop, phone, and tablet. An initial test targeted two
Royal Artillery headings; the exact heading assertion passed on rerun.

No GitHub Pages deployment was made. A fresh HTTPS check matched the
[Box 840 release manifest](release_batch_1578_live.md) and returned
HTTP 200 for the homepage and Oil Companies page.
