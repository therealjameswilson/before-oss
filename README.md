# Before OSS

**The Employers and Institutions Behind America’s Wartime Intelligence Service**

Before OSS is an auditable research pipeline and static publication for the
National Archives OSS personnel-file index, Record Group 226, Entry A1-224. It
preserves every printed row, cautiously separates rows from person entities, and
models immediate pre-OSS affiliation separately from the last civilian employer
before wartime service.



Earlier releases: [historical batch reports and audits, 1579–1634](reports/historical_batches_1579_1634.md) · [Dated quality checks](reports/history/README.md).

## Current state

[Browse Before OSS](https://therealjameswilson.github.io/before-oss/) · [Oil companies](https://therealjameswilson.github.io/before-oss/oil-companies/) · [Download public data](https://therealjameswilson.github.io/before-oss/downloads/) · [Latest research review](reports/release_batch_1677.md)

The index is complete. The employment histories are not. The 23,978 printed
rows on 522 pages are linked to 23,929 active profiles. The project retains
superseded records and flags 719 possible duplicate groups for review.

| Evidence available | People | Share of active profiles |
| --- | ---: | ---: |
| Logged research attempt and source inspection | 23,929 | 100% |
| Verified pre-OSS affiliation, including non-employment roles | 2,642 | 11.0410% |
| Verified named employment or self-employment | 1,063 | 4.4423% |

The categories overlap. A logged search doesn't establish a biography. Of
the 9,453 profiles primarily awaiting archival review, some may require a
visit to examine the original file. The project has examined original file
material for nine profiles across the index.

The public repository includes the pipeline, methodology, website, tests
and redacted [downloads](site/public/downloads). The working SQLite database,
unredacted records, private review notes and credentials stay outside Git.
For dated totals see [research status](RESEARCH_STATUS.md) and the
[coverage report](reports/research_coverage.md).

## Architecture

- `oss_research/`: Python ingestion, validation, entity resolution, source
  adapters, review import, exports, and reporting
- `migrations/`: SQLite schema
- `research/research.sqlite`: durable local source of truth; deliberately ignored
  by Git
- `data/derived/`: regenerable private/internal exports
- `site/`: Astro 6.3.8 + TypeScript static site and redacted public data
- `tests/`: parser, normalization, adapter, and redaction tests
- `scripts/audit_public_identifiers.py`: aggregate-only full-identifier audit
- `scripts/hash_tree.py`: deterministic path-and-content digest for release trees
  for the generated static site and compressed mirrors
- `reports/`: reproducible QA and coverage reports

## Quick start

To preview the published research without the private database, use Node.js 24
as in CI. From the repository root:

```bash
cd site
npm ci
npm run build
python3 scripts/serve_static.py
```

Open [the local Pages preview](http://127.0.0.1:4321/before-oss/).
The build uses only the checked-in public snapshot. No API key is needed.
Keep Astro 6.3.8 in static mode, with local-only development servers and
checked-in images. The passthrough service disables image optimization, and
the npm override keeps Astro on the project's patched Sharp dependency.
Review [Astro's security advisories](https://github.com/withastro/astro/security/advisories)
before adding server rendering, remote images or user-supplied markup.

### Rebuild the index locally

Requirements: Python 3.11+, Poppler (`pdftotext`, `pdftoppm`), Node.js 22.12+,
and npm.

```bash
cd before-oss
python3 -m oss_research init-db
python3 -m oss_research provenance
python3 -m oss_research ingest --pdf data/source/personnel-database.pdf
python3 -m oss_research import-page-reviews research/parser_visual_review_decisions.json
python3 -m oss_research validate-ingest --pdf data/source/personnel-database.pdf
python3 -m oss_research build-identities
python3 -m oss_research refresh-classifications --dry-run
python3 -m oss_research create-pilot --size 75 --batch-name pilot-v1
python3 -m oss_research export-derived
python3 -m oss_research coverage-report
python3 -m oss_research build-public-data

cd site
npm ci
npm run dev
```

When a new explicit rank-normalization rule is added to an existing SQLite
database, run `python3 -m oss_research refresh-classifications` after reviewing
the dry-run count. This only upgrades formerly unknown categories and does not
rewrite printed index fields or reviewed person classifications.

The local site defaults to the GitHub Pages project base path
`/before-oss/`. For a root-path preview:

```bash
PUBLIC_BASE_PATH=/ npm run dev
```

## Verify a published release

The static build reads the compressed profile snapshot generated from
SQLite. It is not copied to the live site; the public profile data stays
partitioned into shards. After a production build, run
`npm --prefix site run check:profiles` to compare the entire snapshot with
the shards and rendered profile directory.

Before committing generated public data, verify that every checked-in asset
matches its manifest:

```bash
python3 scripts/verify_deployed_release.py --local-public-root site/public
```

To stage an export from a closed checkpoint without replacing the files in
your working copy, use an empty temporary directory:

```bash
snapshot_stage=$(mktemp -d)
python3 scripts/stage_public_snapshot.py --database /path/to/closed-checkpoint.sqlite --directory "$snapshot_stage"
python3 scripts/verify_deployed_release.py --local-public-root "$snapshot_stage/site/public"
python3 scripts/audit_public_identifiers.py --database /path/to/closed-checkpoint.sqlite --public-root "$snapshot_stage/site/public"
```

On low-disk systems, use `--update-clean-checkout` instead of
`--directory` to regenerate only the existing site's generated paths.
The command refuses dirty or symlinked output directories or a mismatched
starting manifest. The SQLite checkpoint is still opened read-only and
the exported manifest is checked at the end. If the operation is
interrupted, do not commit the incomplete generated files.

Before staging a reviewed batch, keep the prior checkpoint, import the
same evidence into an independent copy, and compare both results with the
closed database used for the public export. Finish any writers before
running this check. It verifies SQLite integrity, foreign keys, all printed
fields and row-to-person links, stable review tables, and the attempt delta:

```bash
python3 -m scripts.audit_reviewed_checkpoint --baseline BEFORE.sqlite \
  --candidate AFTER.sqlite --replay REPLAY.sqlite --snapshot EXPORT.sqlite \
  --box 731 --expected-attempts 29
```

After the Pages workflow succeeds, compare the deployed public data against a
specific local Git commit, not the current working tree:

```bash
python3 scripts/verify_deployed_release.py --ref COMMIT_SHA \
  --evidence-bundle research/evidence-page-seventy-eight-cheffins-through-chenowith-pathways_batch-403_2026-09-04.json
```

Choose a commit containing that bundle. To check every person on a printed
page, including unchanged profiles, pass `--source-page PAGE_NUMBER` instead
of or alongside the bundle. The read-only check verifies the exact manifest,
every listed asset's size/hash, eight core routes, the paginated source register,
and the selected direct profile URLs. It does not certify the underlying
historical claims.
It uses public HTTPS only, at most four concurrent requests, and never reads
credentials or the private SQLite database. It fails if the live release is
different; do not confuse a newer local dataset with deployed coverage.

## Research commands

```bash
python3 -m oss_research nara-check --dry-run
python3 -m oss_research nara-usage
python3 -m oss_research research --source nara --batch pilot-v1 --max-queries 75 --dry-run
python3 -m oss_research research --source nara --batch pilot-v1 --max-queries 75
python3 -m oss_research research --source loc --batch pilot-v1 --max-queries 75
python3 -m oss_research research --source loc --batch pilot-v1 --max-queries 75 --resume
python3 -m oss_research research --source web --batch pilot-v1 --max-queries 75
python3 -m oss_research export-review-queue
python3 -m oss_research import-adapter-checkpoints research/adapter_attempt_checkpoints.json
python3 -m oss_research import-review-decisions review_decisions.csv
python3 -m oss_research --db research/research.sqlite import-civilian-employment-reviews civilian_reviews.csv
```

Use the civilian-employment import only after inspecting the cited evidence
for individual government roles. The CSV columns are `affiliation_id`,
`claim_id`, `source_id`, `basis`, `evidence_paraphrase`, `review_version`, and
`reviewed_at` (timestamp with time zone). Allowed bases are
`explicit_civilian_employment`, `salary_or_civil_service_grade`, and
`documented_staff_appointment`. The source must already support the dated,
published claim in SQLite. A batch is atomic, an identical replay is safe, and
the importer refuses to overwrite an adjudication. Keep the review CSV private.

To assign a bounded cohort from a checked PDF page without manually editing
the private queue, use the exact printed row numbers. The command rejects
missing or unlinked rows, conflicting assignments, and a batch name already
used for a different cohort; repeating the same assignment is safe.

```bash
python3 -m oss_research assign-page-batch \
  --batch-name batch-580 --page 117 --first-row 1 --last-row 10
python3 -m oss_research research --source loc --batch batch-580 --max-queries 10
python3 -m oss_research export-adapter-checkpoints
```

Batch assignment and adapter queries are discovery checkpoints, not a
reviewed research outcome or proof of a previous employer. Resume the
source-by-source review and import evidence or rejection decisions before
changing a person's terminal research status.

With `--resume`, a batch skips people who already have a saved live attempt
for that source; dry-run plans do not count. This favors first-pass coverage
after interruption. Omit `--resume`, or target `--person-id`, when deliberately
researching further name variants for an already-searched person. The flag
does not claim that a one-query discovery attempt completes the research
protocol.

Automated CIA Reading Room searches are currently unavailable: the
[CIA robots policy](https://www.cia.gov/robots.txt) disallows the adapter's
`/readingroom/search/` route. The adapter checks the current policy and fails
closed without sending a search request. Do not interpret this access limit as
a negative search result or as a completed CIA check. Use a permitted official
source or manual archival review instead; see
`research/source-access-review_2026-09-20.md`.

To inspect a bounded LoC newspaper candidate through the official item JSON
and text-service API without storing source responses, run
`python3 scripts/inspect_loc_candidates.py --batch batch-583 --max-candidates 20`.
This prints short OCR context for human rejection/triage only; it does not
establish identity, save claims, or modify SQLite. Use `--dry-run` to inspect
planned URLs. Import a review-decision CSV after checking the original page
context and retain ambiguous namesakes as private leads.

### Official Army bulk identity triage

NARA makes the *Electronic Army Serial Number Merged File* available as a
separate public bulk-data download (file NAID 1263923). After obtaining
`ASNEF.FIN.zip` or its extracted `ASNEF.FIN.DAT` through the [official Catalog file page](https://catalog.archives.gov/id/1263923),
run the private crosswalk in bounded, resumable batches:

```bash
python3 -m oss_research army-bulk-match --file /absolute/path/ASNEF.FIN.zip --dry-run
python3 -m oss_research army-bulk-match --file /absolute/path/ASNEF.FIN.zip --max-candidates 500
python3 -m oss_research army-bulk-match --file /absolute/path/ASNEF.FIN.DAT --source-page 449 --row-start 1 --row-end 23 --dry-run
python3 -m oss_research army-bulk-match --file /absolute/path/ASNEF.FIN.DAT --source-page 196 --include-waac-prefix --dry-run
```

Repeat the second command until `candidates_remaining` is zero. The file is
verified against the fixed size and SHA-256 in
`data/provenance/army_bulk_manifest.json` before any candidate write. When
given the ZIP, the adapter checks the archive's own fixed SHA-256 too,
then streams the sole payload without extracting it to disk. Candidate
IDs are deterministic, and reruns never overwrite manual assessments. The
restricted SQLite database stores record ordinals and minimal field codes,
but neither a full identifier nor a raw bulk record in candidate evidence.
The command does **not** change research statuses, establish anyone's OSS
identity by itself, create employer claims, or consume Catalog API quota.
Name conflicts and shared index identifiers are explicitly flagged for review.
Army-entry occupation codes are not named employers.
The private `scripts.compare_reviewed_army_fields --include-context`
diagnostic detects Reserve cards through column 80 before reading
shifted nativity and birth-year fields. Keep its output private.
Use `historical_entry_date` to decode the validated 1938–1946 corpus
without the default century of generic two-digit dates.
The optional page and row bounds checkpoint only the audited batch while still
detecting identifiers shared with people elsewhere in the full index.
The opt-in WAAC comparison distinguishes an `A` prefix already printed in
the index from one reconstructed for a bare six-digit field. It normalizes
the hyphen only for comparison and requires the auxiliary grade and branch
codes plus a matching name and initials. Printed-prefix leads,
reconstructed-prefix leads, and exact eight-digit matches are counted
separately. Neither comparison rewrites the index, assigns a gender, or
presumes later WAC service or the date of an OSS assignment.
`python3 -m oss_research export-derived` writes a separate restricted
`research/army_bulk_review_queue.csv`, prioritized by name conflict and
shared-identifier risk. Its private `conflict_triage` column separates names
that differ only in spacing or punctuation from substantive differences; both
remain unreviewed identity leads, never verified matches. That CSV is ignored
by Git and is not a public download.

`--person-id PERSON_ID` rebuilds or researches one person. All stages are
idempotent. API request fingerprints prevent a completed request from being
repeated inadvertently.

`research/adapter_attempt_checkpoints.json` is the tracked, sanitized replay
surface for project-side adapter audits. It retains attempt identifiers,
fingerprints, outcomes, timestamps, and review state while excluding query
text, service identifiers, credentials, response bodies, and private notes.
`scripts/rebuild-all.sh` imports that file, applies its contemporaneous human
review decisions, and then replays later evidence bundles in numeric order so a
clean checkout reproduces the public research-attempt measure without letting
an older discovery decision override a later completed review.
Before a release, run `python3 -m oss_research --db PATH_TO_WORKING_SQLITE
export-adapter-checkpoints --refresh-statuses` against the reviewed working
database. This refreshes the final rebuild's saved status overlay without
replacing any historical attempt or candidate rows.

### Catalog descriptions and archival requests

The [RG 226 discovery report](reports/nara_bulk_rg226_discovery_2026-12-12.md)
and [locator audit](reports/nara_bulk_rg226_verified_locators_2026-12-12.md)
document the bulk-data workflow. A link to an individual file description is
not evidence of digitization or examination. Collection references stay out of
individual file links.

To prepare pull lists from a closed checkpoint with reviewed locators, supply
an existing, empty **private** directory:

```sh
python -m scripts.stage_archival_requests --database research/research.sqlite --directory data/private/pull-list --max-files 50
```

Keep both CSVs outside the site and Git. This command reads the checkpoint
without changing the review queue or contacting the Catalog.

## NARA credentials

Copy `.env.example` to `.env`, supply `NARA_API_KEY` and
`BEFORE_OSS_CONTACT_EMAIL`, and never commit the resulting file. Live NARA
access fails closed if either value is absent. The key is sent only in the
`x-api-key` request header. No live API response body is cached or persisted.

The default monthly project-side hard limit is 10,000 requests and the soft
stop is 9,000. The source population is larger than one standard monthly
allowance, so research must continue across bounded, resumable batches or under
an approved higher NARA quota.

## Public-data boundary

The SQLite database and internal exports may retain service-number evidence for
identity resolution. Public data mask service numbers and exclude credentials,
private notes, low-confidence candidates, raw API payloads, and sensitive
information. A numeric identifier visibly printed in the PDF's rank column is
preserved in the private raw field but replaced by an explanatory masked label
in public profiles and search data. `python3 -m oss_research build-public-data`
enforces and tests that projection.

## Status language

An unresolved profile does not say a person lacked a previous employer. After
the documented minimum protocol is genuinely completed without reliable
evidence, the approved wording is:

> No reliable pre-OSS employer has yet been identified in the accessible sources reviewed.

## Independent-project notice

This product uses the National Archives Catalog API but is not endorsed or
certified by the National Archives and Records Administration.
