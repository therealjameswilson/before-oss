# Batch 1107 — page 197 Army and separation records

Fifteen additional people on page 197 have a saved first review:
one verified civilian employer, six occupation-only, two needing
identity review, and six requiring archival follow-up. Twenty-six
on this page still await a first review.

[James J. A. Hasenei Jr.'s original Army qualification form](https://fromthepage.com/lva/world-war-ii-separation-notices-army-iii/work-1149139-003-107)
gives Service Offset Printing Co., Baltimore, February 1936–June
1944 (sheet 2, field 22). Sheet 1 shows an earlier assignment as a
private in basic infantry training and a later OSS lithographic
pressman role. The form dates Army entry to June 7, 1944, but
does not date the OSS transfer. The qualification form, Army bulk
entry, and index all agree on the privately compared field. The
index's printed A is retained alongside the Army form's J. A.
The named civilian employer and the immediate Army affiliation
are coded separately. No personal addresses or identifiers are
copied from the form; no source images are republished.

On the [Army occupation table](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf),
5-02 means automobile manufacturing, not aircraft manufacturing;
5-97 is a services or amusement foreman group. Four of the six
occupation observations are qualified because the individual's OSS
start date is not established. Neither the codes nor period
namesakes provide a named employer. George W. Hash's Army
observation postdates the agency's abolition and is not used as
pre-OSS evidence. The Donald Haselfeld and Haselfield index lines
are visibly distinct and share a protected field. Their two
comparison results are saved as probable, not merged.

The matcher now accepts the pinned official ZIP without creating a
second 837,221,112-byte file on disk. It checks the archive and
payload checksums separately before writing any comparison; on the
official archive it read exactly 9,200,232 fixed-width records.
The scan rediscovered all 12 existing candidates. Their reviewed
dispositions are represented in the companion CSV (10 accepted,
two probable); repeating the import produced no new decisions.
The optional WAAC comparison had five six-digit checks and no
qualifying name match on this page. No authenticated Catalog API
request was made.

Working totals: 23,978 linked printed rows; 23,934 active person
profiles; 20,008 people with saved attempts (83.5966%); 620 with
verified named employers (2.5905%); 1,403 with verified affiliations
(5.8620%); 18,800 assessed for archival follow-up (78.5493%);
3,926 awaiting first review; and 35,396 attempt rows. There are 714
possible duplicate groups, 617 conflict signals, 9,471 source
registrations, and 5,474 unique documents. Across all claims:
2,077 confirmed, 6,011 high, 3,941 medium, 432 low, 504 conflicting,
and five unresolved.

SQLite integrity and foreign keys passed. The evidence and review
files replayed idempotently. Evidence SHA-256:
`9c4461365bb86fbc43aade2725c86d309674147ee325a28a6204439fedf7e003`.
Continuation: `research/backups/batch1107-page197-army.sqlite` in
the active checkout. This checkpoint is not yet deployed.
