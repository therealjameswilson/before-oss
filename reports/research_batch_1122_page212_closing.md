# Batch 1122 — page 212 first-review closure

All **46** printed lines on page 212 have saved first reviews. Four
had been reviewed in earlier work. This batch added the three
[opening reviews](research_batch_1122_page212_opening.md), 13
reviews of Army and government records, and 26 closing outcomes.
The original spelling and rank columns were visually spot-checked
against the pinned National Archives PDF.

- **Grenville Ross Holden.** The [Congressional Record](https://www.congress.gov/78/crecb/1943/09/20/GPO-CRECB-1943-pt6-6.pdf)
  reprints a 1940–41 roster naming him chief of the Aluminum and
  Magnesium Section at the Office of Production Management. A
  [February 1942 Texas newspaper](https://newspapers.swco.ttu.edu/server/api/core/bitstreams/e8fff05d-25b9-4995-b9bb-14ed1a9e1426/content)
  separately identifies him as a special assistant at the Office of
  Price Administration. His [1947 trade notice](https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1947-10.pdf)
  ties the OPA and OSS work to the same person but does not establish
  transfer dates or pre-OSS private employment.
- **John S. Holladay.** Two December 1933 reports in [The Oregon Statesman](https://oregonnews.uoregon.edu/lccn/sn85042470/1933-12-02/ed-1/seq-8/)
  and [Albany Democrat-Herald](https://oregonnews.uoregon.edu/lccn/sn96088460/1933-12-12/ed-1/seq-2.pdf)
  document his earlier Presbyterian work in Siam. A [1945 report](https://oregonnews.uoregon.edu/lccn/sn96088460/1945-09-14/ed-1/seq-5/ocr/)
  links the same minister and locale to wartime strategic services.
  This is a documented affiliation, not a verified payroll employer.
  The separate Holliday spelling inherits none of the evidence.
- **Stanley M. Holberg.** The [OSS Paris awards board](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf)
  documents his wartime roles but does not supply a predecessor
  assignment. The unlinked Army namesake and later university account
  do not establish his pre-OSS work.
- **Army crosswalk.** The official scan revalidated **9,200,232**
  records. Nine matching name/identifier comparisons support identity;
  seven support coded occupational observations and one a dated student
  observation. One entry is after OSS ended and adds no earlier role.
  Three protected-name discrepancies remain open. Arthur F. and
  Francis A. Holden are not merged. No code observation is a payroll
  attribution or a confirmed direct transition to OSS.

## Coverage

- **23,978/23,978** source rows linked to **23,934** active person
  entities. **715** possible duplicate groups remain visible.
- **20,706 (86.5129%)** with a saved attempt; **3,228** still
  await first review. A first review does not certify full source
  protocol or physical-file inspection.
- **649 (2.7116%)** with a verified named employer; **1,482
  (6.1920%)** with a verified affiliation. **19,440 (81.2234%)**
  have been assessed for archival follow-up, of whom **11,258** are
  specifically marked as requiring archival review.
- **10,073** citation records across **5,908** documents. See the
  [coverage ledger](research_coverage.md) for exact stored
  confidence and research-status totals.

Resume with page 213 and the outstanding identity, chronology and
archival queues. The private checkpoint is
`batch1122-page212-closing.sqlite`. To replay from the opening
checkpoint, run the protected Army matching step if the stored
candidates are not already present and then import the reviews:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 212 --row-start 1 --row-end 46 --max-candidates 180 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page212-army-and-holden_batch-1122_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1122_page212.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page212-closing_batch-1122_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
