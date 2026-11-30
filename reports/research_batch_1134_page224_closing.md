# Batch 1134 — page 224 first-review closure

All **46** printed records have a saved outcome. **44** first reviews
are new since the prior release, including the opening review.
This page has **20** awaiting identity review, **4** awaiting timing
review, **10** occupation-only findings, **11** requiring archival
review, and **1** pre-existing verified employer. No new named
employer is established, and a first review is not completed research.

- **Howard Imbrey:** The [Library of Congress interview](https://tile.loc.gov/storage-services/service/mss/mfdip/2007/2007imb01/2007imb01.pdf)
  and matching September 1942 Army entry support earlier Chapel Hill
  attendance and Signal Corps service, followed by the Army language
  course from which he recalled being recruited. See the
  [opening review](research_batch_1134_page224_opening.md).
- **Albert Anthony Ingegni Jr.:** A [National Archives wartime-record
  discussion](https://text-message.blogs.archives.gov/2017/10/17/the-office-of-strategic-services-and-the-simcol-operation-in-italy-october-1943/)
  identifies his name and rank. The [Berkshire Eagle obituary](https://www.legacy.com/us/obituaries/berkshire/name/albert-ingegni-obituary?id=17486182)
  dates Lee High School graduation to 1939. The later employers and
  undated accounting training are not projected backward.
- **Army comparisons:** The pinned file returned **17** matches for
  **21** eight-digit fields, including **2** already reviewed; no hit
  for **5** seven-digit comparisons tested with a leading zero. Ten
  observations are published without a named employer: two date before
  OSS existed and eight are qualified because the individual OSS start
  is not independently dated. The two spelling variations are left as
  probable leads without attached careers. The exact printed forms
  and separate Joseph H. Immel rows are preserved.
- **Other leads:** USC and wartime language-school accounts contain
  useful same-name careers, but do not independently link Noboru
  Inamoto or Ariaki Larry Inouye to a dated assignment in the index.
  Those leads are recorded for follow-up. They are not counted as
  named employers.

## Coverage

- **23,978/23,978** index rows linked to **23,933** active entities;
  **716** possible duplicate groups and **633** recorded conflicts.
- **21,201/23,933 (88.5848%)** have a saved attempt; **2,732** await a
  first attempt. **665 (2.7786%)** have a verified named employer.
  The broader evidence measure including occupations covers
  **1,523 (6.3636%)**.
- **19,923 (83.2449%)** assessed for archival follow-up; **11,387**
  specifically require it. There are **10,384** citations across
  **6,121** distinct documents. Exact confidence and status totals
  are in the [coverage report](research_coverage.md).

Resume from private `batch1134-page224-closing.sqlite`. The reviewed
bundles and decisions are replayable into a copy of the opening
checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page224-army_batch-1134_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1134_page224_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page224-closing_batch-1134_2026-11-30.json
```

The repeatable, read-only diagnostic verifies the payload digest and
reports only row pointers and comparison metadata, never private fields:

```bash
python3 -m scripts.compare_reviewed_army_fields --database /absolute/path/to/working.sqlite --file /absolute/path/to/ASNEF.FIN.zip --page 224 --include-short
```
