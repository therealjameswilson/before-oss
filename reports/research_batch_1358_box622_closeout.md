# Batch 1358: Box 622 documentary review

Reviewed **23** printed filings at archival location **230/86/38/07**:
page **378**, rows **25–46**, and page **379**, row **1**. The PDF
name/rank and box/notes crops were checked separately. No adjacent
Box 621 or Box 623 row was imported. The notes **Also 327** and
**French** remain as printed.

## Findings

- **Wenzel Profant:** Linda Eischen's [Luxembourg City publication](https://www.vdl.lu/sites/default/files/ons-stad/088_2008/_ausgabe_ons_stad_88-2008_1-72.pdf#page=69)
  reports independent sculpture commissions beginning at seventeen,
  study in Esch-sur-Alzette and Florence, and other prewar trades
  after returning to Esch. Those are separate claims. The municipal
  city hall commission corroborates his sculpture career but does
  not prove he was a municipal employee.
  The CIA's [archived Labor Division history](https://web.archive.org/web/20250220064148id_/https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf#page=39),
  release **C00026664**, identifies him as a Belgian Army second
  lieutenant on the OSS staff and records him with OSS by March 1945
  on printed p. 297. Both pages were checked against the released
  scan. Eischen quotes an earlier account of British Army service
  and radio training. Both descriptions are retained; neither
  establishes the starting dates or formal relationship of those
  assignments, or a direct handoff to OSS.
- **Leopold Proser:** [Radio Guide](https://www.otrr.org/FILES/Magz_pdf/Radio%20Guide/RG%20320130%20-%20Baltimore.pdf#page=5)
  and the [Heinl bulletin](https://www.worldradiohistory.com/Archive-Heinl-Letter/30s/HEINL-REPORT-1933-07.pdf#page=39)
  document performances on WBAL in Baltimore in 1932 and 1933.
  A cast listing is not evidence of a place on station payroll.
  The BBC employment evidence remains visibly qualified; the
  attribution of the broadcaster to this OSS filing is still probable.
- **Army checks:** Nine nonshared exact matches were reviewed. Eight
  were dated while OSS recruitment or service could still have been
  possible, with no individual timing inferred relative to OSS.
  The Enlisted Reserve Corps dates for Arthur Prohl and staff sergeant
  Edward Prorok are not active-duty dates. Lewis Proctor has the
  students category with no named institution. The seven other
  categories name no specific employer. Buster Propes's November
  1945 record is after OSS dissolution and supplies no earlier claim.
- **Unresolved filings:** The two Prorok filings remain separate.
  There is no accepted link from the staff-sergeant card to the
  first-lieutenant filing with the French note. No matching Prohl
  row appears among the 39 printed Box 327 entries; that does not
  resolve the printed cross-reference or establish jacket absence.

## Checkpoint and QA

Added **23** claims (**1 high**, **22 qualified medium**) and revised
**1 high** identity claim in place, with no duplicate person or
employer attribution. There are **61** claim-to-source links in the
bundle, **58** added to the database. All **23** filings received
documented attempts: **13** archival-review dispositions, **8**
temporal-review dispositions, and **2** documented prewar employer
statuses, one newly verified and one previously qualified.

Working coverage is **23,978** immutable index rows, **23,932**
active profiles with documented source inspections and archival
assessments, **803 (3.3553%)** verified employer or self-employment
profiles, **2,085 (8.7122%)** verified affiliation profiles and
**12,104** in requires-archival-review status. There are **15,178**
citations to **8,903** distinct documents. The
[coverage report](research_coverage.md) gives the complete status
and confidence totals. Source inspection is not the same as a
completed history.

SQLite integrity and foreign keys, repeated import, frozen source
fields, person mappings, public coverage totals and targeted
affiliation checks passed. All seven automated checks in the
[200-profile audit](profile_audit.md) passed. The checkout passed
**1,235** tests; the separate private-database fixture also passed.
The public Batch 1341 site was not rebuilt or redeployed.

Resume locally from `batch1358-box622-recheck.sqlite`, or reproduce
the import in a private copy of the Box 621 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box622-closeout_batch-1358_2026-12-05.json
```

Next: **Box 623**, **20** filings on printed p. 379, rows 2–21.
