# Methodology

## Scope

The default `RESEARCH_SCOPE=all_personnel` includes every printed personnel row,
not only commissioned officers. The index includes military, civilian,
technical, administrative, foreign, and Allied personnel. A separate
commissioned-officer flag supports filtering without redefining the source.

## Source extraction

The frozen source is the official NARA PDF for Record Group 226, Entry A1-224.
Its SHA-256 is
`7268492342ab131d3b6d2697cfa4f6856cbdcd16e0ed3877e8d6a0478f58c02b`.

Extraction uses embedded text rather than indiscriminate OCR:

1. `pdftotext -layout` preserves complete row text.
2. `pdftotext -bbox` supplies word coordinates for column assignment.
3. Page-by-page row counts and line content must agree.
4. Repeated headers and footers are identified by position and content.
5. OCR is reserved for a page or row that embedded text cannot recover.

Raw fields are immutable. Normalized names, ranks, categories, service numbers,
boxes, and locations are separate fields.

## Extraction QA

All 522 pages were processed. Pages 1–521 contain 46 printed rows each; page 522
contains 12, for a total of 23,978. Visual selection includes:

- first five pages;
- middle five pages;
- final five pages;
- 50 deterministic random pages using seed 226224;
- every parser-warning page;
- every anomalous row-count page.

One hundred ninety-three pages have durable, replayable visual decisions. The
current audit rules select 92 of them; 101 additional pages are also reviewed.
Three hundred twenty-nine pages still await individual visual comparison.
Pages 136, 207, 215, and 220 were rechecked in batches 604, 613, and 614; pages
221–230 received complete-page comparison in batch 615. Page 184 received
complete-page review in batch 611 after already entering the ledger through a
row-specific parser warning. Those rechecks did not increase distinct-page
coverage. Twenty-three values
are printed in the table's `M I` column while their rank cells are blank: six
civilian grades and seventeen military grades. Their raw cells remain
unchanged. The normalized names omit the displaced grade, the normalized rank
and personnel category use it, and every affected row carries a parser warning
plus a replayable row-specific visual-review decision. Page 117 contains two
independently reviewed military-grade corrections; the importer therefore
validates unique page-row coordinates rather than assuming one correction per
page. Eight additional rows contain all-numeric values visibly printed in the
rank column. Parser version `bbox-columns-v8` preserves those raw cells, emits
`serial_number_printed_in_rank_column`, and normalizes the value as a probable
serial identifier while leaving rank unknown. The public projection masks both
the identifier and the anomalous rank-cell display. Page 46 adds one combined
shift: Wilfred Boulay's printed row places `T/Sgt` under M I, a numeric
identifier under rank, and `Jun-43` under serial. Version `bbox-columns-v8`
normalizes the first two values as rank and private identifier while treating
the third as a date annotation, and emits a dedicated warning. The complete coordinates
and expected raw values are retained in
`research/parser_visual_review_decisions.json` and subsequent page-specific
matching-only review bundles. Parser fixtures cover missing
first names, initials, suffixes, apostrophes, hyphens, foreign notes, civilian
grades, military ranks, numeric rank-column anomalies, the combined
rank/identifier/date shift, multiple column shifts on one page, and unfamiliar
values.

Version `bbox-columns-v8` also recognizes an identical suffix printed in more
than one name column. It emits one normalized suffix while preserving every raw
cell and recording the duplicate-suffix normalization note.

The rank classifier recognizes the printed `Cmdr` abbreviation as a
commissioned naval rank. The replayable `refresh-classifications` command
upgrades only source and single-row person categories that were previously
`unknown_or_indeterminate` under an older rule. It preserves the printed rank,
private identifier, reviewed identity decisions, and already known categories;
`--dry-run` reports the proposed upgrades first. For the batch-607 refresh,
eight source rows and seven person entities were upgraded. The rank and branch
of a historical individual still require the usual identity review.

The same command recognizes explicit MoMM first-, second-, and third-class
ratings (Motor Machinist’s Mate) as enlisted naval grades, subject to printed
branch evidence. The compact `MoMM3` normalizes to `MOMM 3/C`; `MOMMI` is
not assumed to mean `MoMM1`. The [Navy administrative history](https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/n/negro-navy-1947-adminhist84.html)
documents these abbreviations. A rating in the index does not establish a
vessel, the date of a transfer, or a civilian occupation.

## Rows and entities

A `source_record` is one printed line and is never deduplicated. A
`person_entity` is a cautious resolution target. The first automatic pass merges
rows only when both normalized full name and non-empty normalized service number
match. It does not merge on name alone.

Same service numbers attached to different names are retained as possible
duplicate or conflict groups. Common-name research requires at least two
corroborating identifiers beyond the name. Manual decisions are append-only and
imported from CSV.

Public labels for groups linked by a protected identifier are generated from
the member profile IDs, not from the protected identifier. A shared label
marks a comparison for review, not a confirmed alias.

When an exact private identifier resolves to a different name in an official
military file, the project records a visible identity conflict rather than
silently correcting either source. The unrelated subject's name and full
identifier are not copied into public evidence, downloads, or conflict text.
The indexed personnel file receives critical archival-review priority because
only the source file can establish whether the index contains a transcription
error, a reassigned identifier, or another documentary problem.

When direct evidence establishes that two differently printed rows represent
one person, a versioned `person_entity` review decision names the canonical
entity and records the rationale. Both source rows and the superseded entity
remain stored for audit; row links, claims, and attempts move to the canonical
entity. Public profiles and coverage denominators count only active entities.
The private `entity_supersessions.csv` export makes every such decision
inspectable and reproducible.

Identity states are `confirmed`, `high_confidence`, `probable`, `ambiguous`,
`conflicting`, and `unresolved`. Default employer analytics admit only confirmed
or high-confidence identities.

The SQL coverage report and public charts use the same inclusion rule: both
person-level and affiliation-level identities must be confirmed/high-confidence,
the claim must be confirmed/high and published or published-qualified, and
neither the current research status nor the claim may be conflicting. Missing
assessments and `temporal_relation_uncertain` affiliations are excluded from
default totals without removing those records from profiles. Immediate-pathway
charts additionally require `explicit_immediate` or `strongly_date_bounded`;
`probable_immediate` is not counted as an established immediate predecessor.

Each chart deduplicates person entities within a group and publishes its exact
counted-person identifiers, denominator, confidence rule, and research coverage.
People may appear in multiple groups, so group counts are not additive. Academic
employment and student status are separate groups. Geography and sectors count
civilian employment at a named organization or self-employment, not unnamed
occupation-only findings, military units, or universities attended.
An identified employer is a reviewed named organization, an expressly
confirmed historical name, or documented self-employment. A source's
description of an unnamed workplace or a named program that did not itself
identify the employer remains visible as evidence, but is excluded from
employer coverage, the last-civilian-employer chart and featured employers.
The chart exports are regenerated from SQLite, not maintained as a second
authoritative database.

## Affiliation model

The project keeps three questions separate:

1. **Immediate pre-OSS affiliation**: the last documented organization, status,
   or assignment immediately before OSS recruitment, employment, transfer, or
   assignment.
2. **Last civilian employer before wartime service**: the final identifiable
   civilian employer before military service or an intervening wartime
   government assignment.
3. **Other documented pre-OSS employment**: earlier work established as pre-OSS
   without proof that it was immediate.

Relationship types distinguish employment, self-employment, military and
government assignments, student status, unemployment, retirement, volunteering,
professional affiliation, and unknown relationships.

Government assignment does not automatically mean civilian employment. A
separately reviewed source can establish civilian employment through an
explicit hiring statement, a salary or civil-service grade, or a documented
civilian staff appointment. The profile keeps the assignment type and shows
the linked civilian-employment evidence. The same scrutiny applies to federal,
local, and foreign governments. A job title alone does not establish who paid
someone on detail, loan, retainer, or other temporary duty.

First-person or institutional accounts may establish a military-to-OSS transfer
even when no civilian employer is known. Such evidence is published as an
immediate military assignment and never relabeled as employment. If credible
sources agree on an affiliation but disagree on a detail such as duration, the
shared fact may be published with the disputed detail omitted and the conflict
explained in the evidence notes.

Roles can overlap. A person may retain a civilian title after beginning active
military duty, or hold a military commission while assigned to a wartime
government agency. In those cases, the profile records each relationship
separately and explains whether a date describes formal tenure, active work,
or an agency succession. An assignment to the Coordinator of Information
before OSS was established is modeled as a distinct institutional step; the
mere date of COI-to-OSS succession does not establish an individual's exact
transfer-order date. Person pages show the canonical organization and, when
different, the name actually used in the supporting source.

## Time, sources, and confidence

Temporal basis is assessed independently as `explicit_immediate`,
`strongly_date_bounded`, `probable_immediate`, `documented_prewar`, or
`temporal_relation_uncertain`.

Source quality runs from `A_direct_official` through `E_discovery_only`.
Wikipedia, Wikidata, genealogy trees, snippets, and generated summaries may
produce leads but cannot independently support a published employer claim.

Claim confidence is `confirmed`, `high`, `medium`, `low`, `unresolved`, or
`conflicting`.

- Confirmed and high claims may be published as normal facts.
- Medium claims are visibly qualified.
- Low candidates remain in the private review system.
- Conflicts remain visible and are excluded from default aggregates.
- Unresolved profiles remain public with a research-status explanation.

## Minimum completed-research protocol

`no_reliable_result_after_protocol` is permitted only after recording:

- a NARA OSS/index-context check;
- a CIA Reading Room or equivalent official-source check;
- exact-name OSS searches using meaningful variants;
- an employment- or occupation-focused search;
- an applicable institutional, newspaper, obituary, directory, or archival check;
- reasons plausible candidates were rejected;
- whether the indexed physical personnel file should be reviewed.

An automated query alone is not a completed research outcome. The research
attempt count excludes planned and budget-skipped work. First-inspection
coverage counts active profiles with a positive source-inspection count in
the research log. Neither measure verifies an employer or proves that the
minimum protocol has been completed. Archival-assessment coverage records
file-access status or pull priority, not the fraction of folders read.

For an archival pull, start with [Catalog series 1593270](https://catalog.archives.gov/id/1593270)
and choose “Search within this Series.” The [NARA ordering guide](https://www.archives.gov/research/military/ww2/oss/personnel-files.html)
asks for the file-unit title, its National Archives Identifier and the Container ID
shown under archived copies. NARA counts 23,973 series descriptions; the project
counts 23,978 printed index rows. Neither count is a digitization count, and the
difference alone does not identify which descriptions correspond to which rows.
Treat selected online extracts as partial files unless their completeness is documented.

The project identifies some individual file descriptions through NARA's public
RG 226 bulk export. A reproducible comparison independently checks the
initialized name, archival box, and private protected field and withholds
competing links. The [file-locator review](reports/nara_bulk_rg226_verified_locators_2026-12-12.md)
keeps provenance for each accepted NAID. These links locate descriptions;
they do not change identity assessments, employer claims, digitization
flags or whether a file has been reviewed.

The negative-disposition audit inventories evidence *behind* the current
status. It flags missing candidate-rejection notes and recorded access
failures, and separates completed source-adapter entries from source
inspections. A blank note is not evidence that no candidates existed,
and an adapter label embedded in a summary is not a retrievable result.
The audit is read-only. An individual review must adjudicate the
evidence or record why the case still requires an original file before
changing its disposition.

## Source adapters

The NARA adapter reads its key from the process environment, sends it only in
the `x-api-key` header, redacts logs, enforces persistent monthly usage limits,
uses deterministic fingerprints, bounded retries, timeouts, backoff, jitter, and
never persists response bodies. It minimizes live results to stable NAID
pointers and project-authored review notes.

The Library of Congress adapter uses the current loc.gov Chronicling America
collection API. It applies configured timeouts and bounded retries, respects
`Retry-After` instructions, spaces requests by at least 3.2 seconds (below
the [published 20-per-minute limit](https://www.loc.gov/apis/json-and-yaml/working-within-limits/)),
and checks the last project request across runs. A 429 ends the batch and
enforces a durable one-hour-or-longer cooldown; it never becomes a negative
person-search result. Terminal transport failures are recorded in the durable
request audit. Transient terminal failures remain eligible for a later
resumable retry; successful and non-transient completed requests retain
their deterministic fingerprint checkpoint. Sanitized completed-attempt
fingerprints are honored after a clean SQLite rebuild, including LoC adapter
version 2 searches, so the changed rate policy does not repeat those requests.
The CIA adapter checks the
host's current robots.txt before any live discovery request, fails closed if
it cannot verify the policy or the route is disallowed, and honors any
published crawl delay. As checked on 2026-09-20, the wildcard rule disallows
the adapter's `/readingroom/search/` route, so this automated source is
paused. A blocked route does not count as a negative CIA result or complete
the official-source step of the research protocol. Previously recorded
request audits remain for accountability; see
`research/source-access-review_2026-09-20.md`. General web searches are
exported as reviewable discovery plans instead of scraping search-result
pages.

CIA Reading Room OCR is discovery evidence, not an identity decision. When a
released document is available as an image-only PDF, the relevant page is
rendered and inspected before the document supports a public claim. A document
that confirms wartime OSS context but says nothing about the predecessor role
may strengthen identity while leaving the pre-OSS affiliation unresolved.

The official unrestricted Army Serial Number Merged File supplies *identity
leads* wherever the printed index has a compatible eight-digit private
identifier. The bulk crosswalk examines identifier hits, checks the printed
name independently, and retains name disagreements and shared index
identifiers as private review questions. It does not automatically change a
person's identity confidence, research status, or published claims. Reviewed
Army observations are used only when the private identifier and name agree.
The file's own documentation warns of transcription errors, missing ranges,
duplicate identifiers, and the absence of officer records; a later OSS officer
may nevertheless have an earlier Army entry, so neither a hit nor a non-hit
settles commissioned status. Civilian-occupation codes are expanded only when
NARA's compiled code list supplies an unambiguous definition. When the
official raw-code layout and a retired derivative interpretation disagree,
the code is preserved privately and no occupation or employer is published.
A code describing `STUDENTS` is modeled as student status, never employment,
and no school is inferred. The Army's [August 28, 1942 Change 11 to TM
12-310](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
explicitly lists code 992 as Students (printed p. 284). The supplemental
instructions cited in some earlier reviews are dated November 1945 and
May 1947; they corroborate the interpretation but are not May 1943
instructions. An amendment date is not an individual's enrollment date.
An earlier date assumption may have affected held candidates; correct
citations alone do not establish the identity, institution, or service
sequence needed to promote those candidates.

Use the civilian classification table for the entry card, not a military
specialty list with similar numbers. The
[compiled civilian table, PDF image 171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
groups 0-68 with 0-69 as otherwise unclassified semiprofessional work,
and puts stenographers and typists together under 1-37. Preserve those
as categories; neither the code nor the punch-card date identifies a specific
job, employer, or employment interval.
A code describing `STUDENTS` is modeled as student status, never employment,
and no school is inferred. The Army's [August 28, 1942 Change 11 to TM
12-310](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
explicitly lists code 992 as Students (printed p. 284). The supplemental
instructions cited in some earlier reviews are dated November 1945 and
May 1947; they corroborate the interpretation but are not May 1943
instructions. An amendment date is not an individual's enrollment date.
An earlier date assumption may have affected held candidates; correct
citations alone do not establish the identity, institution, or service
sequence needed to promote those candidates.

A military rank observation belongs to its documented date. A private grade
at Army entry does not by itself establish the rank held during subsequent
OSS service or rule out a later commission. Batch 401 therefore preserves
Rene Chatellier's blank indexed rank and indeterminate commissioned status
while citing the earlier Army observation separately. Older classifications
must be reviewed individually when this distinction affects an interpretation.

Adapter audit rows needed to reproduce aggregate coverage are exported to the
tracked `research/adapter_attempt_checkpoints.json` file. This deliberately
sanitized checkpoint retains stable attempt and candidate identifiers,
fingerprints, outcomes, timestamps, and current queue state, but excludes query
text, service identifiers, credentials, response bodies, and private notes.
During a clean rebuild, adapter checkpoints are replayed first, followed by
their contemporaneous human review decisions and then the reviewed evidence
bundles in numeric batch order. This preserves chronology: a later completed
review supersedes an earlier discovery-stage decision.

Parser visual-review decisions are separately preserved in
`research/parser_visual_review_decisions.json`. The rebuild replays those
decisions after extraction and before the validation gate, verifies that every
corrected coordinate still contains the expected raw cells, and then requires
all selected pages and warning rows to have a terminal visual-review state.

## Organization normalization

Names as found are preserved. Canonical organizations are separate records with
historical names, aliases, locations, parent and successor relationships, active
dates, and normalization notes. Subsidiaries, departments, campuses, newspapers,
law-firm variants, and government bureaus are not silently collapsed.

## Public data

The site is a static projection generated from SQLite. It excludes full service
numbers, credentials, private notes, rejected and low-confidence candidates,
restricted data, raw API payloads, and copied source pages. Default aggregates
count unique person entities and exclude unresolved, conflicting, and
low-confidence claims.
