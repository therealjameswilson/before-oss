# Batch 1062: page 317 evidence and release audit

Reviewed November 28, 2026 (America/New_York).

## Evidence and limits

- Rendered the frozen NARA index page and reconciled its 46 rows to 46 active
  person entities in Boxes 518–520. Kept the two A W Merriam ranks and files
  separate, kept both Leon C Messenger entries, and preserved the printed name
  forms and Edwin K Merrill's clipped note.
- Reran the private identifier comparison against the hash-checked Army
  enlistment file (9,200,232 records). The 19 eligible index rows yielded 15
  row-level hits: nine reviewed nonshared matches with compatible names and six
  hits blocked by name conflicts or shared identifiers. Four eligible rows
  had no matching record in this file. Absence is not evidence about employment.
- Read the official occupation lists on physical pages 171, 174 and 175, and
  the wartime Code No. 30 amendment on physical page 304, printed page 284.
  Eight people gained qualified civilian occupation observations. John Merrin
  gained a dated student-status observation from code 992, not a named school
  or an occupation. None of the nine records establishes immediate pre-OSS
  affiliation or last civilian employer.
- Three newly sourced identity leads remain below the public threshold:
  NYPL's 1941 Kurt Merlander folder is listed under non-grantees; Clement E.
  Merowit's 1940 housing subcommittee chairmanship is not established as paid
  employment or linked independently to the indexed captain; and the trade
  press documents Earl Allison Merryman's FCC and Navy chronology without
  establishing that he was the person indexed in Box 519. Each lead has a
  citation and a follow-up action.
- The page has 22 archival-review dispositions, nine occupation-only
  results (eight new), six conflicts, five identity-review cases,
  two verified-employer results and two documented prewar results. The
  stronger employer and prewar results were already present and unchanged.
  No authenticated NARA request was made.

## Reproduction and coverage

- Regenerate the evidence bundle with
  `python3 -m scripts.generate_batch1062_bundle` from the project root.
  Bundle SHA-256:
  `893520f88d20dacef79c73354edef8486ca78e6c12d180528355ab4f58d394bc`.
- Disposable imports were replayed twice before a wording-only refinement of
  five follow-up actions. The resulting structure was eight sources, zero
  organizations, nine affiliations, 12 claims, 40 claim/source links, 32
  person updates and 46 review checkpoints. SQLite integrity and foreign-key
  checks were clean after the canonical import; the 200-profile audit passed
  its seven gates.
- Index: 23,978/23,978 rows linked (100%). Attempted: 17,989/23,935
  people (75.1577%). Verified affiliation: 1,261/23,935 (5.2684%).
  Verified employer: 578/23,935 (2.4149%). Archival disposition assessed:
  16,871/23,935 (70.4867%). These rates are unchanged because this batch
  reassessed people who already had recorded attempts, and the new evidence
  does not qualify as verified employment or affiliation.
- In progress: 1,262 (down 29). Not started: 5,946. Requires archival
  review: 10,510. All statuses and confidence counts are in
  `reports/research_coverage.json`.
- Private register: 8,390 citations across 4,720 unique source documents;
  33,362 saved attempts. Public projection: 23,935 profiles, 1,440 organizations,
  4,969 affiliations, 7,091 sources, and 11,669 claims.
- The code 992 follow-up query identified 187 remaining people with an
  accepted candidate and no published student record, including 182 with
  confirmed/high identity. This is a candidate count, not a claim count:
  each still requires nonshared identifier, date, and overlap checks.
  There are 132 index pages with unstarted profiles; page 153 is the first
  with all 46 people unstarted. Both queues remain open.

## Publication

- Checked manifest: 67 assets, 145,905,022 bytes, SHA-256
  `1d65674bf71d703deb8a1e21f0408b479c62a4a7785c513b1f4fc467e7155d22`.
- The local static build generated 25,431 pages; all internal links resolved.
  The 52,631 unique external URLs were inventoried, not checked individually.
  All nine focused browser checks passed across desktop, phone and tablet.
  The aggregate privacy scan checked 25,503 files against 12,926 normalized
  service identifiers and 120 formatted variants, with zero unexpected
  matches. Four focused Python tests and all 161 local core Python tests passed.
- GitHub [Test](https://github.com/therealjameswilson/before-oss/actions/runs/46221543624)
  and [Pages](https://github.com/therealjameswilson/before-oss/actions/runs/46221544324)
  both passed for commit `94b174414ea7282ddbea83f1a32674a626281d2c`.
  Live verification independently matched the manifest and all 67 assets,
  eight core routes, 48 source-register pages, and all 46 cohort profiles
  (32 updated profiles plus 14 with preserved outcomes).
- A subsequent checkpoint is saved in
  `reports/research_batch_1063_opening.md`; its totals are not part of this
  release.
