# Batch 1097: page 187 research and release audit

All 46 printed page 187 filings remain separate and have a saved first
disposition: one earlier review, six in the [opening review](research_batch_1097_opening.md),
seven in the [focused review](research_batch_1097_focused.md), and 32 here.
This is first-review coverage, not a claim that every case has been resolved.

- [Gideon Hadary’s Senate staff entry](https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=70)
  separates his Department of Agriculture job, November 1944 Army-to-OSS
  pathway and earlier National Affairs Council consultancy. The two Army
  observations are not treated as proof of an exact transfer day or rank sequence.
- [Eleanor M. Hadley’s memoir](https://uhpress.hawaii.edu/title/memoir-of-a-trustbuster-a-lifelong-adventure-with-japan/)
  makes Radcliffe graduate study her immediate known status and describes
  separate student residential duties without establishing compensation. The
  [chapter extract](https://www.irwincollier.com/radcliffe-harvard-economics-ph-d-alumna-eleanor-martha-hadley-1949/)
  gives her 1943 exams and move, while the
  [Maryland exhibit introduction](https://archive.mith.umd.edu/gcr/text/text_46513983.html)
  gives 1944 for recruitment. The exact appointment date is unresolved.
- [Michigan State’s 1937 board minutes](https://onthebanks.lib.msu.edu/recordFiles/157-544-909/SEPTEMBER091937.pdf#page=4)
  document Everett E. Hagen’s salaried economics instructorship. A later
  [MIT announcement](https://libraries.mit.edu/app/dissemination/DIPonline/AC0069_NewReleases/NewsRelease_1970/AC0069_1970/AC0069_197002_014.pdf)
  confirms his OSS and federal planning service but does not date the transfer;
  the National Resources Planning Board role is not labeled immediate.
- Andrew and Konstantin Haensel stay separate. Konstantin’s exact Army match
  gives a broad professional occupation; the published Andrew candidate
  is a late wartime identity lead only. Francis W. Haggerty’s November 1945
  comparison is identity-only; the local Hagio page reads Ikunosuke, not
  the OCR alternative. Neither is assigned an earlier employer.
- Henry C. Hackett’s petroleum production code identifies the industry, not
  an oil company. Nicu T. Hagigogu’s dated duty order and Ryong C. Hahm’s
  earlier unnamed occupations are separate from employer claims.

Page 187: 18 `needs_identity_review`, 11 `occupation_only_found`,
10 `requires_archival_review`, three `conflicting_sources`, two
`verified_employer_found`, one `documented_prewar_employer_found`,
and one `needs_temporal_review`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1097_page187_closing` reproduces 32
attempts, 10 affiliations, 12 claims, 46 claim-source links, 16 source
registrations, and six companion Army decisions. Two imports retained 32
distinct attempts and six decisions, checked against the exact starting
row and person links. SQLite integrity and foreign keys passed. No
authenticated Catalog request or physical personnel-file examination was made.

- Closing evidence SHA-256: `941b067b383e249146f844d844ecf6d00cb6867ccacc0d6dfc6e16493d04be08`.
- Decision CSV SHA-256: `46ae072142b6f93760d38f84fd635496187e5fcabcc29fa80e0115354553b826`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,576 of 23,935 | 81.7882% |
| People with verified affiliations | 1,360 of 23,935 | 5.6821% |
| People with verified employer or self-employment evidence | 602 of 23,935 | 2.5151% |
| People assessed for archival follow-up | 18,395 of 23,935 | 76.8540% |

4,359 people remain unstarted, 1,259 are in progress and 10,887 require
archival review. The corpus contains 713 possible duplicate groups, 616
conflict profiles, 34,958 attempts, 9,103 source registrations and 5,187
distinct documents. Claims: 2,073 confirmed, 5,915 high, 3,842 medium,
305 low, 500 conflicting and two unresolved. Archival assessment is not
file examination.

The public projection contains 23,935 people, 1,539 organizations, 5,567
affiliations, 12,325 public claims and 7,747 public source registrations.
All 67 data assets (153,388,001 bytes) matched the local manifest.
Manifest SHA-256:
`651bd22fa520d10bb2d2d1457fdb4b2452c8db4cbd3f3cac7daebdcbf3880cc1`.

## Validation and publication

All 364 Python tests, the 200-profile stratified audit, the GitHub Pages
base-path build, and 78 browser checks passed, including 30 accessibility
checks across desktop, tablet, and phone. Internal links resolved across
25,534 HTML pages; 53,059 distinct external URLs were inventoried, not all
checked live. The private identifier audit checked 25,606 deployable artifacts
against 12,926 normalized identifiers and 120 variants with no unexpected
matches.

[GitHub Pages deployment](https://github.com/therealjameswilson/before-oss/actions/runs/46283744925)
succeeded for release `6bea97a9f240f97a53ed6c2d0fe047e0290202d9`.
Live verification matched all 67 public data assets, checked eight core
routes and 52 source-register pages, and opened all 46 page 187 profiles
(45 by the three evidence bundles, plus the earlier Moses Hadas profile).
The [independent GitHub Test workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46283744966)
was still in progress at the time of the live check.
