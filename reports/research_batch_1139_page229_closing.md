# Batch 1139 — page 229 first-review closure

All **46** printed entries have saved first reviews; **45** are new
since the preceding public release. The page has **22** identity
holds, **12** requiring archival review, **10** occupation-only
outcomes, **1** newly documented earlier employer outcome and **1**
previously verified employer outcome. A first review is not a
completed research protocol or inspection of the personnel file.

- **Helen H. Jaszi:** Two published biographical accounts place her
  WPA employment in New York before her 1942 move to OSS. They do
  not prove the precise WPA separation date or whether any role
  intervened. Carroll College and the University of Wisconsin are
  documented as education only. See the
  [opening evidence and archive references](research_batch_1139_page229_opening.md).
- **Józef Jankowski and Józef Jasiak:** [Micgiel's Project Eagle study](https://www.universitas.com.pl/pl/ksiazki/1167-2123-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html)
  uses a specific nominal file (RG 226, Entry 210, Box 5, Folder 29)
  to identify them under their earlier names, Józef Parlich and
  Józef Kowalski. Jankowski's mining work names no mine or employer.
  Both men's compulsory German military service is documented as
  an earlier military affiliation only; the arm of service and
  exact sequence from surrender into OSS are not established.
- **Army comparisons:** **12/15** exact fields returned leads
  and **1/2** optional padded fields returned a lead. Nine dated
  civilian categories are retained, three observed before OSS
  was formed and six whose timing relative to the individual's
  entry remains uncertain. The Janik/Janin spelling mismatch, two
  Army records dated after OSS, and the padded Loy L. Jeffers lead
  do not become public roles. The two Jeffery/Jeffry filings remain separate.
- **Archival labels:** The asterisked `Javaman, Proj` and
  `Jedburg, Pers` rows are preserved intact, with context from
  the [NARA inventory](https://www.archives.gov/files/records-mgmt/rcs/schedules/independent-agencies/rg-0226/nc1-226-80-01_sf115.pdf#page=11)
  and [RG 226 guide](https://www.archives.gov/research/guide-fed-records/groups/226.html).
  Neither row names an individual. Inspect the Box 371 covers
  before assigning any personnel to the files. There are 27
  asterisked given-name fields in the index; the asterisk alone
  is not sufficient to classify all of them as non-person entries.

## Coverage

- **23,978/23,978** rows linked to **23,933** active index entities,
  including unresolved labels; **716** possible duplicate groups
  and **636** recorded conflicts.
- **21,426/23,933 (89.5249%)** have saved attempts and **2,507**
  await a first review. **668 (2.7911%)** have verified named
  employers and **1,543 (6.4472%)** have broader verified evidence.
- **20,133 (84.1223%)** assessed for archival follow-up; **11,432**
  explicitly require it. **10,501** citation records represent
  **6,202** unique source documents, and the public release selects
  **8,640** source entries. See [status and claim confidence totals](research_coverage.md).

Private checkpoint: `batch1139-page229-closing.sqlite`. Replay from
a copy of the [page 229 opening checkpoint](research_batch_1139_page229_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page229-army_batch-1139_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1139_page229_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page229-documentary_batch-1139_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page229-closing_batch-1139_2026-11-30.json
```
