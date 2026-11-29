# Batch 1101 — page 191 first-pass review

The [opening checkpoint](research_batch_1101_opening.md) covered 16 filings.
The [closing evidence bundle](../research/evidence-page191-closing_batch-1101_2026-11-29.json)
adds individual outcomes for the other 30. All 46 printed page 191
rows remain recoverable. Of the 46, 23 need identity review, 14 have
occupation-only or other non-employer findings, and nine require
archival review. This is a record of first dispositions, not a claim
that every identity, employer, or physical file has been verified.

## Findings and boundaries

- **Robert Hamlisch.** The [North Dakota military roster](https://www.veterans.nd.gov/sites/www/files/documents/resource/H.pdf#page=21)
  and the index agree on the name and nonshared protected comparison
  field. The original page image gives **AUS**, Army of the United
  States, on 4 November 1942 at Fort Snelling; the OCR is not reliable
  for branch. The [May 1940 issue of The Spectrum](https://digitalcommons.ndsu.edu/may-1940/5/)
  describes his previous agricultural studies in Brno and a conditional
  offer to continue in North Dakota. The [Jewish Museum in Prague](https://collections.jewishmuseum.cz/index.php/simpleGallery/Show/displaySet/set_id/736)
  provides separate period and age context. Prior study is a student
  affiliation, not a civilian employer. The North Dakota offer is not
  enrollment, and a May 1941 issue remains a follow-up lead. The Army
  entry does not establish the date of his first OSS service.
- **Edward Smith Handy.** The [Bishop Museum memoirs](https://hbs.bishopmuseum.org/pubs-online/bpbm-memoirs.html)
  identify E. S. Craighill Handy's early fieldwork; a later obituary
  adds Yale teaching and farming. The fuller-name candidate is
  plausible, but neither source links the person independently to the
  Box 310 filing. Those roles remain outside the verified data.
- **Stoddard Hancock and Edward B. Hamm.** Period sources show a
  property owner in Darien and a Georgia Tech student athlete,
  respectively. Property ownership is not occupation, and the
  athlete's yearbook does not confirm the indexed identity. Neither
  case is counted as an employer finding.
- The opening Army-entry categories remain qualified. The combined
  filling-station or parking-lot code does not establish an oil company,
  and is not transferred to the separate Isaac H. Hammand filing.

## Audit and coverage

The printed names and boxes were visually reviewed. The 30 row,
person, name and box pairs were checked against SQLite. The closing
bundle imported twice without duplicating its 30 attempts, 12 claims,
30 citation links, two affiliations or 18 source registrations.
SQLite integrity and foreign-key checks passed. No authenticated
Catalog API request was used. Closing evidence SHA-256:
`406ddcfd4eec3df6077a9e22d05012c45dee8f69d0f7e6fc76d00f82666bcaa6`.

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 of 23,978 | 100.0000% |
| People with a saved research attempt | 19,757 of 23,934 | 82.5478% |
| People with verified employer evidence | 608 of 23,934 | 2.5403% |
| People with verified affiliation evidence | 1,372 of 23,934 | 5.7324% |
| People assessed for archival follow-up | 18,568 of 23,934 | 77.5800% |

The database has 35,140 attempts and 4,177 people awaiting a first
attempt; 10,942 people have a requires-archival-review status, 1,488
need identity review and 2,766 have occupation-only findings. There
are 713 possible duplicate groups and 620 profiles with conflict signals.
There are 9,232 source registrations covering 5,282 distinct
documents, and 2,074 confirmed, 5,933 high, 3,903 medium, 331 low,
504 conflicting and three unresolved claims. Archival assessment
does not mean a physical file has been examined.

The site projection has 23,934 canonical profiles, seven stable
former profile routes, 1,547 organizations, 5,634 public affiliations,
12,409 public or visibly disputed claims and 7,837 public source
registrations. All 67 canonical data files (154,265,396 bytes) match
manifest SHA-256
`956795fcc09a4b2c862282431786068a99460c81fbeb7affc4f5ed9beb9b5ccd`.

GitHub Pages [deployed the release](https://github.com/therealjameswilson/before-oss/actions/runs/46294638302)
for commit `d1e0af24017015505624b4be7bf9b25287c7aec1`. Live validation
matched all 67 manifest files and loaded eight core routes, 53
source-register pages and all 46 affected profiles. Hamlisch's school
and Army entry and the oil-companies directory were independently
checked at their public URLs.
The [independent GitHub test run](https://github.com/therealjameswilson/before-oss/actions/runs/46294638456)
also completed successfully.

Next: start page 192. The University of Illinois' 1942 trustee
minutes provide a promising dated faculty lead for the Lucian/Lucien
Hanks filing, and the National Park Service history provides a
strong starting point for Barbara Hans. Check their original
filings and disambiguate before attributing either history.
