# Batch 1121 — page 211 evidence checkpoint

This adds **21** saved first reviews to the
[Hogfoss opening](research_batch_1121_page211_hogfoss.md), bringing
printed page 211 to **22/46**. The live release is still Batch 1120.

- **Ralph Hoge (211/35).** The [AFI film record](https://catalog.afi.com/Film/27624-)
  and [BFI production notes](https://bfidatadigipres.github.io/big%20screen%20classics/2022/08/07/citizen-kane/)
  identify him as a grip on *Citizen Kane*, filmed in 1940, and
  identify RKO as the production company, not the payroll employer.
  A [March 1944 Brazilian newspaper](https://hemeroteca-pdf.bn.gov.br/092932/per092932_1944_06308.pdf)
  identifies him as a U.S. Navy lieutenant on a film assignment with
  earlier collaborator Gregg Toland. The
  [Korean historical roster](https://db.history.go.kr/modern/level.do?levelId=ij_013_%241exp)
  identifies Ralph O. Hoge in OSS field photography. Neither his
  first OSS assignment date nor his final pre-OSS Navy unit is proven.
- **Vilo L. Hoffman (211/23).** The [wartime X-2 report](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf)
  credits Vilo L. Hoffmann. The indexed spelling and grade remain
  visible separately; no earlier job is assigned. **Peter W.
  Hoguet's** Naval Institute lead refers to postwar duty, not an
  independently linked wartime appointment or civilian employer.
- **Elsa L. Hohenadel (211/45).** The [university trustees' minutes](https://www.trustees.uillinois.edu/trustees/minutes/1937/1937-10-15-uibot.pdf)
  document an actual paid German assistantship for Elsa Louise
  Hohenadel in 1937. An independent city directory corroborates
  the university role. The appointment remains a private candidate
  claim pending a bridge to the unnumbered index entry. It does not
  appear as the indexed person's employer or count in analytics.
- **Army source review.** Seventeen profiles received separate first
  reviews; **21** candidate decisions were logged, including nine
  accepted links, eight possible links, two conflicts, and two
  rejected different-name returns. Five accepted civilian
  observations give occupation categories only. One later entry
  supports student status, without naming a school. Pre-May 1943
  student codes, nonstudent code 993, spelling differences, and the
  Albert and John Hoffman collisions produce no unsupported roles.

The next **24** profiles were checked against **9,200,232** Army rows
from the pinned file. Ten profiles returned name-only leads; none had
a compatible protected comparison. Notable name-only counts include
**20** for James J. Hogan, **11** for John D. Hoffman, and **4** for
Ralph Hoffman. Those leads are not first reviews or resolved matches.

Working coverage: **23,978/23,978** linked source rows;
**20,640/23,934 (86.2372%)** people with a saved attempt;
**647 (2.7033%)** with verified named employers;
**1,476 (6.1670%)** with verified affiliations;
**19,381 (80.9769%)** assessed for archival follow-up; and
**10,034** stored citation records across **5,879** unique documents.
**3,294** people await a first review. The
[coverage ledger](research_coverage.md) lists dispositions and claim
counts. A saved first review does not establish archival completion.

All **570** Python tests and the **200-profile** audit passed. A
scratch public export changed exactly the **22** page 211 profiles
with saved reviews. It did not publish the Hohenadel candidate
appointment, and its **69** public assets had zero unexpected full
identifier matches. The live statistics were checked separately and
remain at **20,618** attempted, **647** with verified employers and
**19,362** assessed for archival follow-up.

Resume from the private `batch1121-page211-evidence.sqlite` checkpoint
or replay these additions onto the Hogfoss opening:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page211-army_batch-1121_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1121_page211_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page211-film-and-identity_batch-1121_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page211-elsa-hohenadel-lead_batch-1121_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
