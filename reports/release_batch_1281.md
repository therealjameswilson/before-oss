# Batch 1281 public snapshot

This snapshot is generated from the SQLite checkpoint after
[the Box 542 and Corsica research](research_batch_1281_box542_corsica.md).
It incorporates the reviewed data since the [Batch 1264 release](release_batch_1264.md),
including the amended Rhoda Métraux timeline. The public site does
not consume the private database at runtime.

| Measure | Batch 1264 | Batch 1281 |
| --- | ---: | ---: |
| Printed index rows | 23,978 | 23,978 |
| Active people | 23,933 | 23,933 |
| Profiles with a documented source inspection | 23,933 | 23,933 |
| Verified employment or self-employment | 781 | 788 |
| Verified affiliation | 1,950 | 1,968 |
| Profiles assessed for archival follow-up | 23,933 | 23,933 |
| Profiles currently routed to archival review | 12,236 | 12,352 |
| Public claims (including qualified or conflicting evidence) | 14,572 | 14,660 |

These are unique active-person coverage counts, except for index rows
and claims. A first source inspection or archival assessment does
not mean that research is complete. Only eight original-file reviews
are logged in the working checkpoint.

Notable changes include the Corsica minutes' earlier named civilian
workplaces and Mario Motola's Army pathway. Rhoda Métraux's confirmed
Committee on Food Habits employment is still visible as earlier work,
but not labeled as the final civilian employer or as an explicit
transfer to OSS. “Rhoda Motraux” remains a separate indexed filing.
Oil Companies remains a distinct category from general keyword search.

## Preflight

- Public manifest: **67 assets**, **180,699,917 bytes**, SHA-256
  `af52e95baae188c2a5fd39c8114c9dff9e1bb908a5c25a8f50d8ab350b81266a`.
- Identifier check: **12,927** normalized private identifiers and **121**
  formatted variants checked; **zero** unexpected public matches.
- Astro and TypeScript check: **25** Astro files, no diagnostics.
- Research pipeline: **909** Python tests passed.
- Local browser preview: **39** checks passed across desktop, phone, and
  tablet, including the nine new release assertions and 30 axe checks.
- [Stratified profile audit](profile_audit.md): **200** profiles; seven
  database and public-projection checks passed. It does not infer
  gender from names; the index does not provide that field.

Snapshot timestamp: **2026-12-03T01:33:55Z**.

## Deployment and live verification

[GitHub Pages deployment 47013700462](https://github.com/therealjameswilson/before-oss/actions/runs/47013700462)
succeeded for commit `2f39d410257957a88c732d311bef92a6073c5c28`.
The hosted build passed manifest, profile-route, and internal-link
checks. A separate public HTTPS check matched all **67** assets,
**8** core routes, **70** source-register routes, and **50** direct
profile URLs, including all **46** rows on printed page 332.

The hosted [Métraux profile](https://therealjameswilson.github.io/before-oss/people/0c060ee9-da85-5446-94b6-77bc939fd231/)
shows the Committee on Food Habits employment outside the immediate
section. The [Motraux profile](https://therealjameswilson.github.io/before-oss/people/2b4470de-820b-5764-ab28-9b4c71a4f059/)
remains separate. The [Motola profile](https://therealjameswilson.github.io/before-oss/people/8ebb4ef1-4ef5-5069-8d31-4f99974868d4/)
and [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
were also independently checked.

The [full test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/47013700426)
passed: **909** core Python tests, **1,023** historical-batch tests,
and **78** bounded browser checks (including 30 accessibility checks).
All internal links in **26,021** rendered HTML files resolved. The
**54,933** external URLs were inventoried, not exhaustively checked
for live availability. The final static tree's **26,093** artifacts
had zero unexpected identifier matches. GitHub flagged legacy action
runtime versions; this did not prevent the build or tests from passing.
