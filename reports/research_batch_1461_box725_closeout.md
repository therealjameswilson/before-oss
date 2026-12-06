# Batch 1461: Box 725 documentary closeout

Reviewed all **35** distinct Box 725 filings at **230/86/41/01**:
printed p. 435, rows 24–26, 29 and 34–46, and p. 436, rows 1–18.
Printed names, ranks, memberships and all other immutable index
fields are unchanged; nine identity-evidence annotations were updated.

## Findings

- An [original May 9, 1945 OSS order](https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10121.pdf#page=8)
  independently matches the names and protected fields of Staff
  Sergeant Sunday B Smith and Sergeant Warren J Smith. It assigns
  men already with the OSS command to an internal unit. It does
  not date when either entered OSS, and is not evidence of their
  immediate pre-OSS affiliation. Only the inspected PDF images are
  used; the roster and protected matches are not republished.
- The protected Army-card comparisons tested **11** exact fields
  and **five** comparison-only padded leads. Nine Army names
  agree, two disagree, and all five padded leads miss. The Warren
  J Smith record dates reserve entry rather than activation.
  The three student categories name no school or employer.
- Three Thomas R Smith jackets remain separate. Page 436 row 3
  has a matched Army card with a secondary-school teaching and
  principal classification, not a named school. Row 4's exact
  field reaches a card with a missing initial letter in the given
  name and an added Jr suffix. Possible transcription damage
  does not suffice to publish the prior photoengraver attribution.
  The row 8 padded miss cannot corroborate either filing. The
  Warren D mismatch supplies no occupation or unit.
- Stephen J Smith has a dated architects classification, not
  a licensed role, employer or commission. Sunday B Smith's
  filling-station and parking-lot classification supplies no
  named oil employer and is excluded from the Oil Companies list.

The roster is archived as **104-10165-10121**, Special Orders
Number 9, paragraph 4, PDF image 8 (original page 2). The locally
inspected official 2018 release is **900,252 bytes**, **16 pages**,
SHA-256
`91308875b296cdf837448d3f73ba98cfe2c22c11b7673149d655fbed6728a717`.
Two targeted scans cross-checked the document privately against
the original indexed fields. No raw roster PDF or protected field
is included in the commit or the generated public snapshot.

## Checkpoint and review

There are **35** additional inspections (**45,742** total).
Twenty Box 725 filings need identity review; nine are occupation-only;
six primarily require archival review. Project coverage is **23,978**
linked index rows and **23,930** profiles with a logged inspection
and archival assessment. Staged counts: **826** with verified employer
or self-employment evidence (**3.4517%**); **2,268** with verified
affiliations (**9.4776%**); **10,855** in primary archival-review
status; **17,490** source citations; **9,975** distinct document keys.
See [coverage](research_coverage.md) for confidence and status counts.

Two imports and separate replay match stable fields in nine SQLite
tables. Integrity, foreign keys, the 200-profile audit and
**1,674** Python tests passed. Of **102** browser checks, **101**
passed on the initial run; the tablet organizations-directory
accessibility check timed out without an axe result and passed
on an isolated rerun in 15.6 seconds. All nine new checks
passed across desktop, phone and tablet.

The type-checked build preserves **26,327** HTML files,
including all **23,930** matching profile routes and **11** former
routes. All internal links resolve. All **67** manifest assets
passed verification, an independent rebuild reproduced the
manifest, and the protected-identifier scan found no unexpected
matches in **26,399** artifacts. Manifest SHA-256:
`3c3bead08799542b675f2fe17164ce2c4634aaf223e6c54e8e1d46632cba182b`.

This snapshot is staged, not deployed.
The live site still serves [Batch 1459](release_batch_1459.md).

Resume from the closed private
`research/backups/batch1461-box725-audited.sqlite` with
[Box 726](../research/box726-opening_2026-12-06.md).
