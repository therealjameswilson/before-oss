# Batch 1079: page 169 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries
remain distinct and have saved outcomes: 33 need identity review, eight
have a dated Army occupational observation, four require archival
review, and one has a documented earlier employer. Forty-five first
attempts were added in this release, including the eleven in the
[opening checkpoint](research_batch_1079_opening.md). The existing
Humberto Gilleani review remains distinct from the Galleani filing.

- A [1940 newspaper caption](https://dai.mun.ca/PDFs/dailynews/DailyNews19400403.pdf)
  identifies Curtenius Gillette Jr. with the American Volunteer
  Ambulance Corps as the group sailed for France. An [archive-based
  wartime chronology](https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf)
  corroborates the rare name and lieutenant grade during the OSS
  years. The printed Gilette spelling remains, and volunteer service
  is not classified as employment.
- A [published obituary](https://www.legacy.com/us/obituaries/nytimes/name/jeanette-pepper-bello-obituary?id=51985045)
  names Jeanette M. Gillerman Pepper Bello's Wellesley economics study
  and her later OSS service. [Museum provenance](https://artmuseum.princeton.edu/art/collections/objects/44241)
  corroborates the name. The earlier affiliation is student, not
  employment. A [1948 Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt4/pdf/GPO-CRECB-1948-pt4-16-2.pdf)
  entry was not projected backward.
- The opening checkpoint documents Daniel S. Gillmor's role as
  publisher of *Friday*, Chadbourne Gilpatric's government service on
  the Board of Economic Warfare preceding Army OSS service, and Alfred
  L. Gilks's 1941 Naval Reserve activation and earlier film credit.
  A film credit by itself does not prove employment at the producing
  studio.
- Neal Gilkyson's same-name wartime employment lead is qualified as
  an identity lead, not a reported employer. The [Navy biography](https://www.ibiblio.org/hyperwar/OnlineLibrary/photos/pers-us/uspers-g/h-glmore.htm)
  of Howard Walter Gilmore is not assigned to Howard B. Gilmore.
  The extra initial in the Harold Gilstrap Army record remains
  unresolved. No postal work was published through this candidate.

## Reproduction and coverage

`python3 -m scripts.generate_batch1079_page169_bundle` reproduces 34
first attempts, four claims, two affiliations, ten claim-source links
and seven source registrations. The accompanying Army review decision
preserves one candidate as plausible. Bundle SHA-256:
`6409df3a0c19a9b1e3d741cdf85bdafcf1a62a28fb68c812714d275ebf30c3f5`.
The second disposable replay created no duplicate review decision.
The canonical SQLite integrity and foreign-key checks passed; no
authenticated Catalog API request or physical personnel-file review
was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,761 of 23,935 | 78.3831% |
| People with a verified affiliation | 1,317 of 23,935 | 5.5024% |
| People with a verified employer finding | 585 of 23,935 | 2.4441% |
| People assessed for archival follow-up | 17,611 of 23,935 | 73.5784% |

There are 5,174 unstarted profiles, 1,261 in progress, 10,705 requiring
archival review, and 34,140 logged attempts. Archival assessment does not
mean a physical file was examined. The evidence register contains 8,764
registrations across 4,988 distinct documents. There are 713 possible
duplicate groups and 603 conflict profiles. Claim confidence: 2,062
confirmed, 5,829 high, 3,615 medium, 288 low, 487 conflicting and two
unresolved.

## Validation

- The public projection contains 23,935 profiles, 1,491 organizations,
  5,255 affiliations, 11,988 claims and 7,433 source registrations.
  The local verifier matched all 67 assets (149,812,419 bytes), at
  manifest SHA-256 `5771df96697c1982a7eb520a97a78f5ceb85df0ab384c79caa6dd037cfb4b0e0`.
- All 253 Python tests passed. The automated stratified 200-profile
  audit passed seven checks; it does not infer gender from names.
- The Node 24 production build and all 84 browser checks passed,
  including 30 accessibility checks at three screen sizes. All 23,935
  profiles matched the 26 public shards. All internal links resolved
  across 25,484 HTML pages; 52,877 external URLs were inventoried,
  not all requested live.
- Public redaction found zero unexpected matches across 25,556
  artifacts, 12,926 protected values and 120 formatting variants.
- [GitHub Pages deployment 46247369304](https://github.com/therealjameswilson/before-oss/actions/runs/46247369304)
  succeeded for `188c86d493bc9f98eddc4b5b164db53b9c92278b`. Live
  verification compared all 67 assets by hash and checked eight core
  routes, 50 source register pages, and 45 direct profiles. The
  [Oil Companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  remains at 15 people and 16 historically named companies.
- The [independent Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46247369306)
  succeeded. [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/188c86d493bc9f98eddc4b5b164db53b9c92278b/reports/research_coverage.md)
  is pinned to the release. Later working cases appear in the
  [Batch 1080 opening checkpoint](research_batch_1080_opening.md).
