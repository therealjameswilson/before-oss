# Data dictionary

The stored temporal category `documented_prewar` means documented work before
OSS, without a claim of immediacy. The public badge reads **documented pre-OSS**
because this category can include wartime work. Its legacy machine-readable
value is preserved for compatibility. Date-precision notes accompany all
three profile affiliation categories.

SQLite is the durable source of truth. CSV, JSONL, compressed JSON, and website
assets are generated projections.

## Core tables

| Table | Unit | Purpose |
|---|---|---|
| `source_records` | One printed PDF row | Immutable source transcription plus separate normalized fields |
| `person_entities` | One cautiously resolved person | Identity, personnel classification, research state, and archival state |
| `person_source_links` | One entity-row link | Resolution assessment and evidence |
| `archival_catalog_file_locator_reviews` | One independently checked file pointer | Printed row, linked person, file-unit NAID, previous locator and pinned public Catalog export provenance; not a personnel-file review |
| `entity_supersessions` | One reviewed entity consolidation | Superseded and canonical IDs, decision pointer, rationale, and timestamp |
| `organizations` | One canonical historical organization | Names, aliases, sector, location, parent/successor relationships |
| `affiliations` | One person-organization/status relationship | Role, occupation, dates, immediate/last-civilian flags, confidence |
| `claims` | One historical assertion | Claim text, evidence summary, identity and temporal assessments |
| `sources` | One cited item or archival record | Stable URL/identifier, creator, repository, date, locator, quality |
| `claim_sources` | One claim-source relationship | Support, contradiction, or context with locator overrides |
| `research_queue` | One person | Resumable priority, tier, batch, attempts, and next action |
| `research_attempts` | One planned or live source action | Query, outcome, rejections, notes, version, and timestamps |
| `candidate_matches` | One unreviewed or reviewed lead | Identity, source, organization, affiliation, or duplicate candidate |
| `review_decisions` | One append-only human decision | Target, decision, rationale, reviewer, and version |
| `pipeline_runs` | One CLI stage invocation | Configuration, checkpoint, counts, status, and redacted error |
| `request_audit` | One unique adapter fingerprint | Query audit without response body or credentials |
| `api_usage_monthly` | One adapter-month | Persistent successful and failed request counts |
| `page_qa` | One PDF page | Row counts, anomaly flags, render path, and visual review state |

`research/parser_visual_review_decisions.json` is the base versioned replay
artifact for 83 visually audited pages; page-specific review bundles bring
the current distinct total to 107. The base file records 63 matching-page decisions and
23 row-specific normalized-field corrections across 20 pages, together with
the frozen PDF hash, expected raw cells, reviewer, timestamps, and notes.
Multiple corrections may occur on one page, but every page-row coordinate must
be unique. Import refuses a correction if its coordinate or raw values have
changed.

`research/adapter_attempt_checkpoints.json` is a versioned, sanitized replay
projection rather than the authoritative database. Its column-oriented arrays
preserve stable attempt/candidate IDs, request fingerprints, outcome metadata,
timestamps, and the affected person research states. It excludes query text,
service identifiers, credentials, response bodies, and private notes. The
pipeline imports it first, applies its contemporaneous human review decisions,
and then replays later evidence bundles in numeric order.

## Important `source_records` fields

| Field | Meaning |
|---|---|
| `source_record_id` | Stable UUID derived from the frozen PDF and page-row coordinate |
| `source_page`, `source_row_number` | Printed-row location |
| `raw_row_text` | Immutable extracted row |
| `*_raw` | Exact indexed field text |
| `display_name`, `normalized_name` | Search/display projection; never overwrites raw spelling |
| `rank_normalized` | Conservative rank normalization |
| `serial_number_normalized` | Private identity-resolution value; masked in public data |
| `personnel_category` | Transparent controlled classification |
| `commissioned_officer` | True, false, or indeterminate |
| `parser_confidence` | Parser assessment from 0 to 1 |
| `requires_visual_review` | Parser-warning flag |
| `visual_review_status` | Not reviewed, matched, corrected, or unresolved visual decision |
| `entity_resolution_status` | Link/review state independent of the person entity |

When an all-numeric value is visibly printed in `rank_raw`, parser version
`bbox-columns-v8` preserves that private raw value, leaves `rank_normalized`
unknown, and copies the value to `serial_number_normalized` for cautious
identity resolution. Public profiles replace the raw rank-cell value with
`Numeric identifier printed in rank column (masked)` and expose only the usual
four-character masked suffix. When the same row also carries a military rank
in the middle-initial cell and a month-year annotation in the serial cell,
version `bbox-columns-v8` normalizes the displaced rank and numeric identifier
separately, retains the month-year text only as an immutable raw annotation,
and emits `rank_identifier_date_column_shift` for visual review.

Personnel categories distinguish Army, Navy, Coast Guard, and Marine Corps
commissioned and enlisted service where the branch is documented. Raw rank
abbreviations remain unchanged; a branch-specific category may be assigned
later from reviewed external evidence. Printed `Coast G` notes take precedence
over generic Army or naval interpretations of ranks such as `Lt`. Unfamiliar
grades remain `unknown_or_indeterminate` until supported.

Migration 008 rebuilds the `source_records` table with the same complete
personnel-category constraint used by `person_entities`. This keeps every
printed row immutable while allowing later reviewed Marine Corps and Coast
Guard classifications to survive a full from-source rebuild.

## Important `affiliations` fields

| Field | Meaning |
|---|---|
| `organization_name_as_found` | Historical wording in the supporting source |
| `relationship_type` | Employment, assignment, student status, and other controlled relationships |
| `immediate_pre_oss` | Whether the claim answers research question A |
| `last_civilian_pre_service` | Whether it answers research question B |
| `pre_oss_temporal_basis` | How the chronology is established |
| `identity_confidence` | Confidence that the evidence belongs to the indexed person |
| `claim_confidence` | Confidence in the affiliation claim |
| `employer_name_status` | Employment only: `named` attests that the source identifies an employer; `unnamed` explicitly records that it does not; null means no separate assessment. A linked named organization can establish the employer unless explicitly ruled unnamed. A free-text description alone never establishes one. |
| `source_quality` | Independent source-quality category |
| `publication_status` | Draft/review/public/conflict/rejection state |

## Public export fields

`personnel_public.csv` and `.jsonl` contain identifiers, indexed/display names,
identity and personnel states, research status, source-row count, page, box,
location, and a masked serial suffix.

In public profile JSON, `archival_file.nara_catalog_id` is the person-level
Catalog pointer used for the file-description link. The Army enlistment
dataset (NAID 1263923), the OSS series (NAID 1593270), and legacy non-NAID
references are not represented as individual file descriptions. Those
original references remain in private data; file digitization and file review
are still assessed separately.

`organizations_public.csv`, `affiliations_public.csv`, and
`sources_public.csv` include only publication-qualified records. Headers remain
present when there are zero rows so downstream consumers can validate schemas.

`entity_supersessions.csv` is a private audit export. It records entity
consolidations without removing either stored person row. Superseded entities
are excluded from public profiles, search results, and coverage denominators;
their immutable source rows appear on the canonical profile.

The public build rejects forbidden field tokens including raw/full serial fields,
raw row text, private research notes, error fields, and API-key markers.
The public profile field `notes_as_indexed` replaces sensitive record-type
notes with `[note withheld]`. The private, immutable printed transcription is
unchanged. This marker is different from an empty notes cell.

## Public analytics projection

`data/analytics.json` (with a gzip mirror) is a generated, non-authoritative
projection of the reviewed SQLite data. It contains six chart groups: immediate
affiliations, last civilian employers, civilian-employer sectors, immediate
relationship types, academic employment versus study, and employer geography.
Each chart has a `denominator` of unique qualifying people, a `scope` definition,
and complete `rows` with `label`, `count`, `organization_id` when applicable, and
sorted `person_ids` for audit. Counts are unique within each group and may
overlap between groups. The shared confidence/counting rules and research
coverage accompany the data. No full private identifiers or review notes are
included. `featured_profiles` selects three eligible employer profiles
deterministically; `public_claim_confidence` and `archival_priorities` are
separate distributions with claim-record and person-entity denominators.
