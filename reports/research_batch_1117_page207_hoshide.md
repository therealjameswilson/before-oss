# Batch 1117 — page 207, Hideo Hoshide

The rendered index and its embedded text agree: `Hideo` is in the
last-name column and `Hoshicle` is in the first-name column. The
official Army file uses Hoshide, Hideo and matches the private,
nonshared field exactly. The [first-person Densho
interview](https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-185-6-transcript-6b3818fc83.htm)
confirms his OSS service, and contemporary newspapers corroborate the
documented spelling. The printed row is unchanged.

- [The Japanese American Courier, September 28, 1940](https://downloads.densho.org/ddr-densho-96/ddr-densho-96-698-mezzanine-d2cf279e2e.pdf)
  and [March 1, 1941](https://downloads.densho.org/ddr-densho-96/ddr-densho-96-720-mezzanine-1317f9bf79.pdf)
  identify him as sports editor in Seattle. Densho's narrator profile
  identifies prewar employment there.
- [The Minidoka Irrigator, May 6, 1944](https://downloads.densho.org/ddr-densho-119/ddr-densho-119-86-mezzanine-7d661c2a1b.pdf)
  credits Hoshide as guest editor, and the [September 16 issue](https://downloads.densho.org/ddr-densho-119/ddr-densho-119-102-mezzanine-fdfc95d4f4.pdf)
  names him as editor-in-chief. These mastheads establish an editorial
  affiliation during incarceration, not payroll terms or a civilian
  government appointment.

Neither role is labeled immediate or last civilian before service.
The Army entry does not date recruitment; the Box 332 file remains a
priority for resolving the sequence. Page 207 has **45** remaining
first reviews; **13** previously generated Army candidates remain
unadjudicated in that cohort. The official file was rechecked at
**9,200,232** rows with the pinned input hashes.

Working totals: **23,978/23,978** linked records; **20,437/23,934
(85.3890%)** researched at least once; **640** verified named
employer profiles; **1,455** verified affiliation profiles;
**19,200** assessed for archival follow-up; **3,497** awaiting a first
review. There are **9,846** citations across **5,748** source documents.
SQLite integrity and foreign-key checks and all **545** Python tests
passed. This checkpoint is private; the published snapshot remains
Batch 1116.

Resume from protected backup `batch1117-page207-hoshide.sqlite`.
From the Batch 1116 backup, replay the evidence and candidate decision:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page207-hoshide_batch-1117_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1117_page207_hoshide.csv
```
