# Batch 1149 release verification

[Before OSS](https://therealjameswilson.github.io/before-oss/) is live
at `8f17c11840a2e2bb0a3d9aaeb9a9ddc12c61d7a7`. The
[GitHub Pages workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46449995067)
built and deployed the site.

Independent live checks matched **67** public assets
(**163,555,593** bytes), **8** core routes, **59** source-register
pages, and all **46** page 239 profiles. The manifest SHA-256 is
`f1f104d79ed317ba897a09fba5fbe09e4bf1e41afaaca5a17d96a128cd4d7166`.
The [Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
is live with **17** documented people.

| Measure | Published total |
| --- | ---: |
| Printed index rows preserved and linked | 23,978 |
| Active profiles | 23,933 |
| People with saved research attempts | 21,837 (91.2422%) |
| People with verified named employers | 675 (2.8204%) |
| People with broader verified affiliations | 1,578 (6.5934%) |
| Profiles assessed for archival follow-up | 20,561 (85.9107%) |
| Profiles assigned to archival review as research status | 11,494 |
| People awaiting first review | 2,096 |

The public payload passed its identifier audit with no unexpected
matches. All **616** Python unit tests passed locally after clearing the
incomplete local build, and the deterministic **200-profile** selection
passed the automated consistency audit. The local production build
ran out of disk space; the GitHub Pages build succeeded. The
[independent CI test run](https://github.com/therealjameswilson/before-oss/actions/runs/46449995047)
passed **81** browser checks (including **30** accessibility checks),
**767** historical-batch tests, the internal-link check and the
built-site identifier audit.
See the [page 239 closeout](research_batch_1149_page239_closing.md)
for the actual evidence decisions.

The [page 240 opening reviews](research_batch_1150_page240_opening.md)
are working research and are not included in this release.
