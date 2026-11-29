# Batch 1091: page 181 research and release audit

Reviewed November 29, 2026 (America/New_York). All 46 original rows
have a saved first disposition and remain distinct. Twelve first reviews
are described in the [opening checkpoint](research_batch_1091_opening.md).
This is not a finding of a prior employer for all 46 people.

- The [Marine Corps history](https://www.govinfo.gov/content/pkg/GOVPUB-D214-PURL-gpo66817/pdf/GOVPUB-D214-PURL-gpo66817.pdf#page=172)
  names the Drake Hotel as William F. Grell's documented last civilian
  employer before U.S. wartime service. Camp Elliott is a separate
  military predecessor to OSS. Earlier Hotel St. Moritz employment and the
  still-unnamed brewing-malt importer are treated separately; Leon Grell's
  earlier grain trade supplies an occupation, not an employer.
- [University of Maryland athletics records](https://umterps.com/documents/download/2023/7/11/MLAX_Record_Book_Thru2023-2.pdf#page=38)
  and a [July 1942 newspaper](https://oregonnews.uoregon.edu/lccn/sn85042472/1942-07-17/ed-1/seq-8.pdf)
  document Ramon Grelecki's collegiate lacrosse and campus ROTC.
  Cadet lieutenant colonel is not an active-duty Army rank. The sources
  do not establish employment or the immediate predecessor to OSS.
- The [June 2, 1942 Johns Hopkins commencement program](https://jscholarship.library.jhu.edu/bitstreams/ba33d82b-13b4-4166-9976-661d1c9799a6/download#page=1)
  names Alexander J. Gretes as a degree candidate. The identity remains
  probable; degree conferral, pay and his wartime appointment are not
  asserted. Yves Gresselin's wholesale-grocery and Centurie evidence also
  remains qualified. The original French file for Jean Greuzard-Burc was
  inaccessible; the alternate surname is retained as a private lead.
- Five closing Army matches support dated occupation categories only. The
  Army's Griesdorn form is documented as a variant of the indexed Edwin J.
  Griesdon based on a nonshared protected field and the close name. The
  Stephen F. Griegal result is not assigned to the separate Greigal filing.
  The Charles F. Grider and Charles F. Crider rows share a protected field
  but remain in separate boxes; no occupation is assigned to Grider. Three
  accepted records with indeterminate codes corroborate identity only.

Page dispositions: 15 `occupation_only_found`, 15 `needs_identity_review`,
13 `requires_archival_review`, one `needs_temporal_review`, one
`conflicting_sources`, and one `verified_employer_found`.

## Reproduction and coverage

`python3 -m scripts.generate_batch1091_page181_closing` regenerates 34
closing attempts, eight affiliations, ten claims, 34 claim-source links,
ten source registrations, and nine identity decisions. Replays retained
34 distinct first attempts and nine decisions without foreign-key errors.
Closing bundle SHA-256:
`51c9d1294e31015f83270b9e0dd8780fc46870dc24f237839c4fb2cccc246772`.
No authenticated Catalog request or physical personnel-file examination
was part of the review.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows linked | 23,978 of 23,978 | 100% |
| People with a saved attempt | 19,304 of 23,935 | 80.6518% |
| People with verified affiliations | 1,343 of 23,935 | 5.6110% |
| People with verified employer or self-employment evidence | 596 of 23,935 | 2.4901% |
| People assessed for archival follow-up | 18,133 of 23,935 | 75.7593% |

4,631 profiles remain unstarted, 1,259 are in progress, and 10,829
require archival review. There are 713 possible duplicate groups and 604
conflict profiles. Corpus-wide: 34,685 saved attempts, 8,958 source
registrations and 5,097 distinct source documents. Claim totals: 2,069
confirmed, 5,884 high, 3,772 medium, 295 low, 488 conflicting and two
unresolved. Archival assessment does not imply that a physical file was
examined.

The public projection contains 23,935 profiles, 1,524 organizations,
5,466 affiliations, 12,208 public claims and 7,622 source registrations.
All 67 public data assets (152,153,004 bytes) matched the frozen manifest.
Manifest SHA-256:
`9a93a880ddeded180e16de86abeb9ec6e97cb342fbf5a6b3cdca26c7b7953806`.

## Validation and publication

The eight targeted Batch 1091 Python tests, repeat import, SQLite quick
check and the [stratified 200-profile audit](profile_audit.md) passed.
All 321 Python tests passed with a private replay database. The production
build and all 81 browser checks passed, including 30 accessibility checks
across three viewport sizes. Internal links resolved across 25,518 HTML
pages; 52,986 distinct external URLs were inventoried, not all checked live.
The public identifier scan found no unexpected matches across 25,590
deployed-form artifacts, 12,926 normalized identifiers and 120 format variants.

[GitHub Pages deployment 46271058826](https://github.com/therealjameswilson/before-oss/actions/runs/46271058826)
succeeded from `88daa1a11762d9b1f54722f226289104a4c02e48`. Live verification
matched all 67 public files, opened eight core routes and 51 source-register
pages, and validated all 46 reviewed direct profiles. The [independent Test
workflow](https://github.com/therealjameswilson/before-oss/actions/runs/46271058825)
also passed. The [page 182 opening checkpoint](research_batch_1092_opening.md)
is not part of this public snapshot.
