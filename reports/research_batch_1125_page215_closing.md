# Batch 1125 — page 215 first-review closure

All **46** printed rows have a saved first review. Two were reviewed
before this batch; **44** changed in the public snapshot. The source page
was rendered to check original names and grades. First review is not a
claim of exhaustive online search or original personnel-file inspection.

- **Reeve Hoover:** A [Yale alumni record](https://www.mindmapchannel.com/Obit/Yale%20Obit%201951-52.pdf)
  names a prior employer, Columbia Title Insurance Co., and dates his
  OSS assignment to January 1944. The preceding Fort Knox instructor
  posting is a separate military assignment. Exact transfer date and
  last civilian employer are not established.
- **Edgar M. Hoover:** The [Michigan Alumnus account and Pittsburgh
  release, transcribed together](https://www.irwincollier.com/harvard-economics-ph-d-alumnus-edgar-m-hoover-1932/),
  connect the economics professor to OSS. Harvard and Michigan are
  earlier named employers. His National Resources Planning Board and
  Office of Price Administration roles are distinct government
  assignments. There are no dates proving an immediate transfer.
- **John C. Hoooker Jr.:** The [NPS history](https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm)
  corroborates the rank, initials, suffix and wartime OSS identity as
  John C. Hooker Jr. The triple-o index spelling is preserved. OSS
  training is not published as an earlier job.
- **Army comparisons:** Seven exact-name, nonshared comparisons support
  six dated civilian occupations and one student observation without a
  named institution. Two different-name comparators were held as
  conflicts and assigned no occupation. The two Hooker, Robert E.
  Hoover, and Hopper/Hoppers filing pairs remain separate.
- **Open leads:** Carl Hook's report in a dissertation footnote and
  George A. Hopiak's officer-candidate roster entry are not promoted
  to confirmed pre-OSS affiliations. The roster needs an independent
  bridge and an OSS start date.

## Coverage

- **23,978/23,978** linked index rows; **23,934** active entities and
  **715** possible duplicate groups.
- **20,841/23,934 (87.0770%)** have a saved research attempt;
  **3,093** await a first review. On page 215, three have a verified
  employer status, one an earlier documented employer, six occupation
  only, one temporal review, 18 identity review, and 17 require
  archival review.
- **652 (2.7242%)** have a verified named employer; **1,486
  (6.2087%)** have a verified affiliation; **19,557 (81.7122%)** have
  an archival-follow-up assessment. **11,312** require archival review.
- **10,129** citation records across **5,941** unique documents. The
  [coverage ledger](research_coverage.md) gives confidence, status and
  personnel-category breakdowns.

Resume with page 216 and the unresolved and original-file queues.
The private checkpoint is `batch1125-page215-closing.sqlite`. To
replay over the Reeve Hoover opening checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 215 --row-start 1 --row-end 46 --max-candidates 180 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page215-army_batch-1125_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1125_page215_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page215-closing_batch-1125_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
