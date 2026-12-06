# Batch 1398: Box 662 documentary review

Reviewed all **20** filings at `230/86/39/06` on
[printed p. 401](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=401),
rows **16–35**. Also reviewed the possible duplicate on
[printed p. 400](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=400),
row **29**, Box **660**, without moving it into Box 662. All names,
ranks, boxes and locations were checked on renderings without the
service-number column.

## Findings

- **Walt Whitman Rostow.** Columbia’s 1941–1942 departmental
  [budget](https://www.irwincollier.com/category/columbia/page/5/)
  identifies him as an economics instructor. A
  [November 30, 1942 department letter](https://www.irwincollier.com/columbia-economics-department-in-wwii-excerpt-from-letter-to-president-butler-nov-1942/)
  already places him in war work in Washington. Both transcriptions
  identify the original archival folders. Columbia remains his last
  documented civilian employer; neither document supplies an exact
  payroll end date or identifies another federal employer between
  Columbia and OSS. His Yale degrees and the [1936 Balliol Rhodes
  scholarship](https://archives.balliol.ox.ac.uk/History/rhodes1.asp)
  are separate educational affiliations.
- **Robert Rossow Jr.** The [September 1940 Foreign Service
  Journal](https://afsa.org/sites/default/files/fsj-1940-09-september_0.pdf#page=38)
  documents assignment as **vice consul at Vancouver**. The
  [June 1943 roster](https://afsa.org/sites/default/files/fsj-1943-06-june_0.pdf#page=58)
  places him in **Panama**, a distinct wartime posting. No source
  makes either an immediate OSS transfer. The [March 1940
  biographical notice](https://afsa.org/sites/default/files/fsj-1940-03-march_0.pdf#page=44)
  supplies separate dates for his Colgate and Georgetown studies.
- **Stephen O. Rossetti / Stephen O. Rosetti.** The double-t
  filing has no printed field. The unique literal-name
  [Army intake card](https://catalog.archives.gov/id/1263923)
  and [VA memorial](https://www.vlm.cem.va.gov/STEPHENOROSSETTI/209DC)
  agree on the name, 1918 birth cohort and Army service. The card
  supports **January 16, 1941** Army entry and a general
  office-clerk category, not a named employer. The single-t filing
  has the same grade but no independently matching second record.
  A shared possible-duplicate group preserves two records and
  exposes the comparison without carrying the work claim to Rosetti.
- **Harold R. Rossmiller.** The [1937 thesis catalog
  entry](https://digitalcommons.unmc.edu/mdtheses/544/) and the
  [National Park Service account](https://www.nps.gov/articles/instructing-for-dangerous-missions.htm)
  of Army Medical Corps Captain Harold Rossmiller at an OSS site
  support the identification. The medical studies are shown under
  the historical **University of Nebraska College of Medicine**
  name, without inferring an earlier hospital or private practice.
  The record now has an archival-review status, not an
  employer-found status.
- **Other Army checks.** Four exact unshared fields with matching
  names support Army entries and qualified civilian categories:
  Peter S. Rossello, Thomas G. Rossi, Otto Rossmeyer and Joseph A.
  Rost. None names a workplace or educational institution. The
  businesses in Rossmeyer’s obituary have no documented pre-service
  dates. Lawrence F. Rossi and Tovio D. Roswall have exact-field
  name conflicts; no role was attributed from those cards. Harold
  T. Rossman’s padded match remains a lead. Dominic Rossow’s
  one-digit-off June 1946 card does not date his wartime service.

## Coverage and validation

Added **21** attempts, **16** new public affiliations with
corresponding evidence claims, **2** public identity conflicts and
**6** withheld leads. Three prior affiliations and two identity
claims were updated under their existing IDs. Box 662 dispositions:
**6** identity review, **5** archival review, **4** temporal review,
**2** conflicts, **2** occupation only, **1** verified employer.
The Box 660 comparison remains in identity review. No new
individual joined the verified named-employer count.

The checkpoint preserves all **23,978** linked rows and **23,931**
active profiles. Every profile has a documented attempt, source
inspection and archival assessment. **44,147** attempts, **16,055**
citations and **9,363** unique cited documents are recorded.
**813** profiles have verified named employers (**3.3973%**),
**2,166** have verified affiliations (**9.0510%**), and **11,745**
are explicitly in archival-review status. There are **718** possible
duplicate groups. Named-employer affiliation records across active
profiles by confidence: **92 confirmed**, **1,017 high**, **399
medium**, **3 low**, **4 conflicting**, **1 unresolved**. The
[coverage report](research_coverage.md) gives the exact disposition
and all-claim confidence counts.

Repeat import, integrity and foreign keys passed. Printed fields,
row mappings and supersessions are unchanged. Checked all **21**
public projections and the implemented checks on **200** stratified
profiles. Verified **67** public assets (**198,629,898 bytes**).
The production identifier scan found zero unexpected full service
numbers across **26,272** files. Manifest SHA-256:
`87ef2bd67d03a99a8a7222e6dbae55493cb69e0dfd5fb8e15ca325081f714592`.

Astro built **26,200** routes under `/before-oss`. All **23,931**
profiles and **10** legacy profile redirects matched the public
projection. All internal links resolved; **55,564** external URLs
were inventoried, not all fetched. The Python suite ran **1,433**
cases, with the one ingestion-dependent skip verified separately.
All **18** targeted browser checks passed on desktop, tablet and phone.

The [public website](https://therealjameswilson.github.io/before-oss/)
still serves independently verified Batch 1396. This checkpoint is
staged, not deployed.

Replay on a private copy of the prior checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box662-closeout_batch-1398_2026-12-05.json
```

Next: **Box 663**, **27** visually checked filings on printed
p. **401**, rows **36–46**, and p. **402**, rows **1–16**.
The [official National Archives account](https://www.archives.gov/research/holocaust/art/oss-art-looting-investigation-unit-reports.html)
corroborates Theodore Rousseau’s National Gallery and naval attaché
pathway while leaving the precise transfer date to be verified.
Preliminary Army screening covered **13** eligible Box 663 fields:
**4** matching names, **7** name disagreements (including **1**
shared field), and **2** misses. These are comparison results,
not attributed roles. Interpret the cards and independent sources
before importing that box.
