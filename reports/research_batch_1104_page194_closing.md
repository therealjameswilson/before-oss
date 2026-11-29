# Batch 1104 — first reviews complete on page 194

The [opening](research_batch_1104_page194_opening.md),
[cross-border and Army review](research_batch_1104_crossborder_army.md),
and closing work account for all 46 printed filings on index page 194.
On the page, one has a verified named employer with a documented Army
predecessor to OSS, one has a verified earlier named employer, ten have
occupation or student observations, 24 require identity review, one
requires chronology review, and nine require examination of archival
records. A saved first disposition does not mean a personnel file was
examined or an earlier job found.

## Findings and limits

- **Harry H. Harper Jr.** Robert E. Mattingly's official
  [Marine Corps history](https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf)
  (printed pp. 89, 91 and 218) dates his start as a Reader’s Digest
  editor to 1934. The history then traces Army service at Camp Edwards
  and Fort Ord before OSS entry in August 1943. The civilian employer,
  immediate Army affiliation, prior Army posting, and Yale attendance
  are separate records. The January 1944 Marine Reserve commission
  came after OSS entry; it supports the indexed Marine branch, not a
  pre-OSS Marine assignment. The job departure date and the exact
  Fort Ord unit remain open.
- **John J. Harnicker Jr.** The same history (printed p. 84) and the
  [April 25, 1945 recommendation](https://wartimearchive.com/document/oss-notes-from-british-office-of-security-coordination)
  place him in the Marine Corps during OSS service. They establish
  neither the prior posting nor civilian work. The indexed `Platoon`
  text is unchanged, although the person classification reflects the
  documented enlisted rank. The [muster rolls](https://www.archives.gov/research/military/marine-corps/muster-rolls)
  are the next route, not records reviewed for this profile.
- **Christopher B. Harmer.** The [CIA history](https://www.cia.gov/resources/csi/static/OSS-Double-Agent-Operations.pdf)
  and [Companies House declaration](https://find-and-update.company-information.service.gov.uk/company/00462420/filing-history/MzAzMzI2ODkyOGFkaXF6a2N4/document)
  give a plausible but unconfirmed British candidate. The latter gives
  a different middle initial; Allied collaboration itself does not
  show direct employment or transfer. The candidate remains in private
  comparison records. Similarly, Baylor's Brooks Harman report and a
  1970 court appearance are leads, not evidence of an earlier employer.
- The [1954 Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1954-pt8/pdf/GPO-CRECB-1954-pt8-9-1.pdf)
  names Douglas P. Harper with a different protected field. The
  [1940 Delaware National Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2022/06/National-Guard-of-the-State-of-Delaware-1940-WM.pdf)
  names Harold D. Harrington but does not establish a second matching
  identifier. Neither is an attribution. Three Army bulk-file nonhits
  do not establish absence of service. The two Simon C. Harrington
  filings remain separate.

## Coverage

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows preserved and linked | 23,978 / 23,978 | 100.0000% |
| People with a saved research attempt | 19,895 / 23,934 | 83.1244% |
| People with verified named employer evidence | 616 / 23,934 | 2.5737% |
| People with verified affiliation evidence | 1,393 / 23,934 | 5.8202% |
| People assessed for archival follow-up | 18,695 / 23,934 | 78.1106% |

The closing work records 28 first attempts and one archival escalation
for a person with earlier attempts. No one on this page remains in
progress or awaiting a first review. Across the index there are 35,280
saved attempts, 4,039 people without a first attempt, 714 possible
duplicate groups, 618 conflict signals, and 9,379 citation registrations
across 5,406 distinct documents. The [coverage report](research_coverage.json)
provides the exact status and personnel-type distributions. Among
claims attached to named employment affiliations: 75 confirmed, 744
high, 279 medium, two low, and one conflicting. All claim types combined:
2,075 confirmed, 5,968 high, 3,937 medium, 378 low, 504 conflicting,
and five unresolved.

## Reproduction and verification

Reimporting the reviewed evidence is idempotent. The status-only
checkpoint refresh checked 13,212 existing entries and updated 369
stale status/next-action rows without changing any historic attempt or
candidate row. The next refresh had nothing to change. The original
index and parser fields are unchanged; two mutable identity review
fields changed for two source records. SQLite integrity and foreign
keys, 433 Python tests, and the 200-profile integrity audit passed.
The index cannot support a gender stratum by itself; the audit reports
that limitation instead of inferring gender from names.

The generated public dataset has 23,934 profiles, 1,557 organizations,
5,689 affiliations, 12,477 public or visibly disputed claims and 7,915
public source registrations. Two production builds matched byte for
byte across all 25,559 HTML pages and assets. All internal links resolve;
external URLs are inventoried separately. The full-identifier scan
found zero unexpected matches across 25,631 built files. All 67
public-manifest assets verified locally (155,037,693 bytes;
SHA-256 `24ba34437be7f92fbffbad103697d2389abbc89367f76a45941ad9a4e9526c78`).
All 81 browser checks passed on the project base path, including 30
axe checks across desktop, phone, and tablet. All 23,934 rendered
profiles agree with their public snapshot and remain directly reachable.

The [GitHub Pages run](https://github.com/therealjameswilson/before-oss/actions/runs/46304029925)
and [GitHub tests](https://github.com/therealjameswilson/before-oss/actions/runs/46304029918)
passed for commit `db8ff7a556046d19074ae8388b31073cca0e4afa`. A separate
live check matched all 67 asset hashes and sizes and loaded eight core
routes, all 53 source-register pages, and all 47 updated profiles.

Evidence bundle SHA-256:

- Focused: `801065c2b75f18924d5e3e5944cd92087ff7537388dc7aa7317237bb6ad88910`.
- Closing: `a519423243856bf6005b29dfec9a0f88e6d2323082e16baf037c71da0061155d`.

Private continuation: `research/backups/batch1104-page194-release.sqlite`
in the active checkout. No live authenticated Catalog request was made.
Next: the remaining first passes start on page 195 with Stephen H.
Harrington and the Harris filings, including two separate Dorothy
Harris entries. Do not carry the result for either Simon C. Harrington
into Stephen's filing.
