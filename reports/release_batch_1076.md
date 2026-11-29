# Batch 1076: page 166 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 printed entries on
page 166 have individual dispositions: 31 need identity review, seven
have an occupation without a named employer, three require archival
review, two have conflicting sources, two have documented earlier
employment (one previously completed and one qualified), and one has
a verified employer result. This batch contributes 45 first attempts,
including the three documented in the [opening checkpoint](research_batch_1076_opening.md).

- George Gerbner's [university archive](https://gerbner.annenbergschool.org/sectionID-18.html)
  documents the Chronicle job and the Army-to-OSS sequence; a reproduced
  [1943 byline](https://kgerbner.substack.com/p/the-san-francisco-chronicle)
  supports the newspaper role. The lieutenant filing remains separate.
  Jacob W. Getzels's named institutions are student affiliations.
- A [Pan American Institute memorial](https://seer.ufu.br/index.php/revistabrasileiracartografia/issue/download/2532/495)
  supports Gerlach's 1933 and 1935 geography degrees. The California
  campus in 1935 is unspecified; the 1943 doctorate is not assigned as
  pre-OSS and the Wisconsin appointment is postwar. The
  [Queen's alumni register](https://www.queensu.ca/alumni/community/awards-and-fellowships/distinguished-alumni-achievement-award/past-recipients)
  attests Maynard Gertler's 1939 degree, not a workplace.
- The [1941 AHA program](https://www.historians.org/wp-content/uploads/2024/08/1941-Annual-Report.pdf)
  and [Sarah Lawrence archives](https://www.sarahlawrence.edu/archives/exhibits/making-faces/)
  support earlier employment for the historian Leo Gershoy. The link to
  the sparse OSS entry is qualified and excluded from verified-employer
  counts. The 1944 OWI affiliation is not presented as a transfer into OSS.
- The [OSS roster](https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf)
  corroborates first lieutenant Alexander M. Georgiades, but not a link
  to the separate Alex Georgiades row. The Greek Army volunteer passage
  in the Kent State dissertation is about Rodney Young, not Georgiades.
- The Dutch source documents a plausible Pieter Gerbrands namesake without
  proving an OSS link or preceding assignment. Wilburt German, Herbet
  Gersten and the original spelling Isisdoros Georgitsis are preserved.
  A draft-card screening lead does not resolve the Georges–Georgitsis
  shared field; neither the occupation nor an alias is assigned from it.

## Reproduction and coverage

`python3 -m scripts.generate_batch1076_page166_bundle` generates the
42 first attempts and updates, 14 claims, ten affiliations, 49
claim-source links, 16 registered sources, three organizations and 13 Army
decisions: six accepted, five plausible and two conflicting. Bundle
SHA-256: `e2b4d5e027f273fe2c864554d6c46a4ec77a8cc6763a5b82f7f767f415a3fda8`.
No authenticated Catalog API request or physical personnel-file review
was used.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Linked printed rows | 23,978 of 23,978 | 100% |
| People with a saved attempt | 18,625 of 23,935 | 77.8149% |
| People with a verified affiliation | 1,306 of 23,935 | 5.4564% |
| People with a verified employer finding | 580 of 23,935 | 2.4232% |
| People assessed for archival follow-up | 17,479 of 23,935 | 73.0269% |

There are 5,310 not started, 1,262 in progress, 10,690 requiring
archival review and 34,002 saved attempts. The database has 8,691 source
registrations across 4,939 documents, 713 potential duplicate groups
and 600 conflict profiles. Claim confidence: 2,058 confirmed,
5,815 high, 3,569 medium, 288 low, 487 conflicting and two unresolved.
Archival assessment is distinct from physical examination.

## Validation and publication

- Disposable replay was idempotent, and the canonical SQLite integrity and
  foreign-key checks passed. The automated 200-profile audit passed all
  seven checks; it does not infer gender from names.
- The public projection has 23,935 profiles, 1,482 organizations, 5,202
  affiliations, 11,925 claims and 7,364 source registrations. Local
  verification matched the 67-asset, 149,137,815-byte manifest:
  `d2c697b5d0fcd61d56ec10956952494984decbda6359d0c4c7847359644c4e2f`.
- All 233 Python tests passed after the import completed. The project-base-path
  build generated 25,475 HTML pages and matched all 23,935 profiles to the
  26 directory shards. All internal links resolved; 52,828 external URLs
  were inventoried, not all checked live. The public privacy scan checked
  25,547 artifacts against 12,926 protected values and 120 variants with
  zero unexpected identifier matches.
- The 81 browser tests passed, including 12 release-specific tests
  and 30 accessibility checks at desktop, phone and tablet sizes.
- The [GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46241961673)
  succeeded from commit `6144de6891b2c8d8ea78ff39ef938f23d763ab9c`.
  Independent live verification matched all 67 manifest assets, eight
  core routes, 50 source-register pages and 45 newly reviewed profiles.
  The [oil-company category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  was verified separately: 15 people and 16 companies.
- The [independent GitHub Test run](https://github.com/therealjameswilson/before-oss/actions/runs/46241961689)
  records the additional remote checks.
  [Deployed coverage](https://github.com/therealjameswilson/before-oss/blob/6144de6891b2c8d8ea78ff39ef938f23d763ab9c/reports/research_coverage.md)
  is pinned to the published snapshot. The
  [Batch 1077 opening checkpoint](research_batch_1077_opening.md)
  describes the two subsequent reviews in the working database.
