# Batch 1099 — page 189 opening checkpoint

Checked and imported on 2026-11-29. Four previously unstarted filings on
printed PDF page 189 (rows 20, 29, 30 and 44) now have a saved disposition.
Two other page 189 filings already had research; 40 of the 46 remain
unstarted. This checkpoint has not been included in a public build.

## Evidence decisions

- **Kay (Katherine Murphy) Halle**: the [NARA accession summary](https://www.archives.gov/research/accessions/2006-quarter-4)
  documents employment at Cleveland station WGAR and OSS service beginning
  in 1942. The station's license exhibit differs on her start year; the
  evidence supports WGAR as a pre-OSS employer, not an exact start date or
  demonstrated last civilian post. Newspaper bylines and dates need further
  evidence before either Cleveland newspaper is treated as an employer.
- **Maurice Hyman Halperin**: the [Congressional Record, attachment A](https://www.govinfo.gov/content/pkg/GPO-CRECB-1960-pt13/pdf/GPO-CRECB-1960-pt13-7-1.pdf)
  and the [federal career profile](https://www.archives.gov/files/research/jfk/releases/2022/104-10172-10112.pdf)
  support University of Oklahoma teaching and separately a Coordinator of
  Information appointment preceding OSS. A faculty reinstatement during
  continued leave does not prove a return to teaching.
- **Morris Halle**: a checked Army record and [Paul Kiparsky's scholarly
  biographical account](https://web.stanford.edu/~kiparsky/Papers/halle_obituary.pdf)
  support City College engineering study before Army service. The college
  is not counted as an employer; the specific transfer to OSS remains open.
- **Thomas F. Hall**: the supported Army entry has occupation code 999
  (unclassified); it does not identify a prior occupation or employer.
  The personnel file remains a priority for archival review.

## Reproducibility and coverage

The [evidence bundle](../research/evidence-page189-halle-halperin-opening_batch-1099_2026-11-29.json)
has SHA-256 `06f51cb7ed1252c10c6dd1878cd581f93653ca3277d96141bccc2b2792034268`.
The protected-identity review decisions have SHA-256
`a06a6787eeec4b7d50081685ecd58585508f3f273bf7e8d2dd222569635c2805`.
A repeat import into the scratch database left four unique research
attempts, two accepted identity decisions, five affiliations, six claims,
21 claim-source links, 11 source registrations, and four organization
references. The same four outcomes are present in the working database,
with SQLite integrity and foreign-key checks clean. All 372 local Python
tests passed. No authenticated NARA Catalog API requests were made.

Of 23,978 printed index rows, all 23,978 are linked to a person or
unresolved identity. Among 23,935 active person entities, 19,626 (81.9971%)
have a saved attempt, 604 (2.5235%) have verified employer or self-employment
evidence, 1,365 (5.7029%) have verified affiliation evidence, and 18,445
(77.0629%) have been assessed for archival follow-up. Assessment is not
physical file review. There are 4,309 unstarted and 1,259 in-progress
entities; 10,899 require archival review. The database holds 35,008
attempts, 713 possible duplicate groups, 617 conflict profiles, 9,145 source
registrations (5,217 distinct source documents), 2,073 confirmed claims,
5,924 high, 3,858 medium, 308 low, 501 conflicting, and two unresolved.

The four outcomes moved two profiles to `verified_employer_found` (506
working total) and two to `requires_archival_review` (10,899 working
total); other research statuses are unchanged from the
[published counts](research_coverage.md). These status counts are not the
same as the separate measures of employer evidence or archival assessment.

Next: continue the 40 pending page 189 filings, including Samuel Halpern's
first-person interview and the Georgetown finding aid, Burton C.
Hallowell's institutional record, and the unresolved Army candidates for
Norris M. and Joseph C. Hall. Compare identities and dates before importing
claims. Do not treat leads as established evidence.
