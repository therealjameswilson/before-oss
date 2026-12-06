# Batch 1459: Box 723 documentary closeout

Reviewed all **31** filings for Box 723, location **230/86/41/01**:
printed p. 434, rows 13–42, and p. 435, row 6. The latter, Mehlon B
Smith, is interleaved with Box 724 entries. Names, rank, box, and
location were checked visually; all index fields and person-to-row
memberships are unchanged. Eight identity-evidence annotations were
updated. No filings were merged or split.

## Findings

- The bounded cross-check tested **11** exact private fields and **one**
  comparison-only padded lead: eight compatible Army cards, one surname
  discrepancy and three misses. A separate bounded name scan showed
  why common names and initial-only filings are not enough to choose a
  wartime record. A matched card is independent evidence of an entry
  event, not necessarily an immediate pre-OSS assignment.
- Howard E Smith's two filings have distinct private identifiers and
  different Army intakes and occupation categories. Jack C Smith's
  miscellaneous petroleum and coal products category names no employer
  and does not qualify for the Oil Companies directory.
- James B Smith's December 1942 Enlisted Reserve Corps card is not an
  activation order. Its civilian classification refers to students
  under the amended Army code list (PDF image 304), not a named school
  or paid job. James G Smith's 1941 intake is dated, with no specific
  civilian occupation assigned.
- A surname discrepancy on the Army card associated with Jesse L Smith
  may be a transcription error. The earlier chauffeur/driver attribution
  is withheld pending independent corroboration; the public profile
  preserves the conflict. No work or unit is assigned from that card.
- A remembrance on a Joseph W Smith obituary page mentions OSS but does not link
  independently to the indexed captain. The Raleigh directory lead
  cannot be attributed to the indexed major Judson B Smith. Reed's
  account of Mahlon Brewster Smith is insufficient to equate either
  the Mehlon B or the Brewster M jacket with the psychologist.

## Checkpoint

The bundle saves **31** additional inspections, for **45,674** total.
Box 723 outcomes are 19 needing identity review, seven occupation-only,
and five requiring archival review as their primary status. It adds eight dated Army
events and one student classification, revises seven older affiliation
rows, and leaves the verified named-employer count unchanged. Two
additional people qualify for verified affiliation coverage under the
default pre-OSS confidence and timing rules. Counts: **23,978** linked
printed rows, **23,930** profiles with attempts and archival assessment,
**827** verified named employers (3.4559%), **2,263** verified affiliations
(9.4567%), **17,459** citations, and **9,969** distinct documents.
**10,888** people remain in the primary archival-review status; this is
not the count of all people who may need an archival visit.

Importing twice is idempotent. A separate replay matches stable fields
across nine tables. SQLite integrity and foreign keys, the automated
200-profile stratified audit, and **1,666** Python tests pass. The
stratified audit cannot infer gender from the index and does not certify
that every dossier has been examined. See [current coverage](research_coverage.md).

Resume from the closed private checkpoint
`research/backups/batch1459-box723-audited.sqlite` in the active research
checkout. The next [opening review](../research/box724-opening_2026-12-06.md)
is Box 724.
