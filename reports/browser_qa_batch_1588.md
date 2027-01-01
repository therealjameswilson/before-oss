# Export and browser QA: Box 849

The independent SQLite replay matched **10** stable tables. The 32 new
attempts were confined to Box 849 and a repeat did not duplicate them.
All seven checks of the 200-profile audit passed.

The production build generated **26,516** HTML pages at the
`/before-oss/` project base path with no Astro or TypeScript diagnostics.
The route audit matched **23,930** static profiles in **26** public shards
and **11** former profile URLs. All internal links resolved; **56,891**
distinct external URLs were inventoried, not all fetched.

All **67** public manifest assets verified, totaling **220,536,456** bytes.
The manifest SHA-256 is
`fec9fb10c2cc058aa40d52a3f0eabe77080d39770f68b80336bc817995d4fd49`.
The privacy check scanned **26,588** built artifacts against **12,927**
normalized protected identifiers and **121** formatted variants and found
**zero** unexpected matches. The bulk Catalog comparison data is private and
is not part of this site build.

All **78** release browser checks passed on desktop, phone and tablet,
including **30** axe checks without serious or critical violations and
**9** runs of Box 849 regressions. The **12** new Python tests passed in
focused runs. The full Python suite was not reverified in this checkpoint:
the runner stalled during test discovery, and a diagnostic timeout placed
it in Python's module-file read before test execution.

No deployment was made. The [Box 840 public release](release_batch_1578_live.md)
manifest still matches, and the homepage and Oil Companies returned HTTP 200.
