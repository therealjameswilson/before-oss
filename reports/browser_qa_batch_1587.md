# Export and browser QA: Box 848

The complete Python suite ran **1,922** tests with **1** skip and no failures.
All seven checks in the [200-profile audit](profile_audit.md) passed. The
replay comparison checked **10** stable tables, found no out-of-box changes,
and confirmed that a second import did not duplicate attempts or mutate the
reviewed data.

Two independent snapshot exports were byte-identical. All **67** public
manifest assets were verified (220,496,638 bytes); the manifest SHA-256 is
`ae0ce2df44733c1a4392eb8e31a93940e5850d032d93a3f0d36a5caaf1753d43`.
The evidence bundle's protected-identifier scan found no unexpected matches.

The static production build generated **26,515** pages with no Astro or
TypeScript diagnostics. The route audit verified **23,930** matching person
pages in **26** public shards and **11** former profile URLs. All internal
links in the built pages resolved; **56,879** distinct external URLs were
inventoried for separate live checking.
The protected-identifier scan checked **26,587** built artifacts against
**12,927** normalized identifiers and **121** formatted variants, with
**zero** unexpected matches.

All **78** release-focused Playwright checks passed on desktop, phone and
tablet using the `/before-oss/` project base path. These include **30** axe
checks with no serious or critical violations and **9** runs of the Box 848
regressions across the three viewports.

The public identity summary for a rejected directory namesake does not
repeat that candidate's speculative employer. The source and exact lead remain
in the private attempt log. Public regression cases also distinguish the FHA
job from an immediate transfer, Athens student work from employment, the Hyde
and Portland roles from one another, and Wludyka's earlier Army service from
his later OSS rank and clerk assignment.

No deployment was made. The live public manifest still matches the
[Box 840 release](release_batch_1578_live.md); the homepage and Oil Companies
both returned HTTP 200. Historical all-batch browser assertions and the
exhaustive live external link scan are outside this bounded release test.
