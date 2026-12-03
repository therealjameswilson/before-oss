# Batch 1294: Box 558 and Franz L. Neumann's earlier affiliations

Rechecked **15** one-log dispositions in Box 558, with **one**
additional documentary review for the established Franz L. Neumann
profile in Box 557. Eight of the 15 require original-file research,
four need identity review, and three have qualified occupation or
student results. No new employer was verified.

## Franz L. Neumann: Berlin, London and Des Moines

In a [March 11, 1937 letter](https://agso.uni-graz.at/archive/manheim/en/8_down/dlfiles/neumann.pdf#page=1)
to Ernest Manheim on Des Moines Public Schools adult-education
letterhead, **Franz L. Neumann** describes serving as a forum leader
for three weeks. The archival transcription names the **Division of
Public Forums**. It does not supply precise appointment dates or
show whether he was paid, so this is an earlier professional
affiliation and not a confirmed employer.

The archive's [biographical note](https://agso.uni-graz.at/archive/manheim/en/4_gb/neumann.htm)
and the [Karlsruhe library dissertation record](https://katalog.bibliothek.kit.edu/bib/39446)
support doctoral study at the **London School of Economics**,
documented in 1936. The Graz note also reports lecturing at the
**Hochschule für Politik** in Berlin from 1928 to 1933; this is
qualified because the [institutional history](https://www.polsoz.fu-berlin.de/en/polwiss/osi/geschichte_profil/index.html)
corroborates the academy's name, not his appointment. The existing
Institute for Social Research and Board of Economic Warfare claims
are unchanged.

These findings belong only to **Franz L. Neumann** in
[Box 557, p. 340](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=340).
The separate **Franz L. Newmann** filing in
[Box 558, p. 341](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=341)
shares an initialized name except for the spelling but has neither a
grade nor a protected reference. Both profiles are now flagged for
comparison of the signed applications. Neither record was merged,
and the Box 558 profile received none of the scholar's claims.

## Box 558: three Army matches and remaining identity questions

| Indexed name | Army record | Civilian category |
| --- | --- | --- |
| Martin D. Newman | December 3, 1942, Enlisted Reserve Corps | Student, school not named |
| Morton Newman | April 29, 1943, enlistment | Student, school not named |
| Vidma Newton | April 28, 1943, enlistment | Loom fixer, workplace not named |

The matched [Army records](https://catalog.archives.gov/id/1263923)
and the [civilian code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
establish the coded entries. They postdate formal OSS creation and
do not date the study or work against individual OSS entry. Reserve
entry does not establish the start of active duty. For Vidma
Newton, request Box 558 at **230/86/37/04**, not the **230/86/37/05**
location printed beside the other records reviewed in this cohort.

- **William L. Newman:** rows 27 and 28 repeat the name,
  protected reference, box and location; only row 27 prints **1st Lt**.
  Both immutable rows still link to one person. The checked
  [Army register](https://archive.org/details/officialarmyregi1945unit)
  and comparison-only padded search did not substantiate an outside
  identity or earlier posting.
- **Stephen M. Newmark:** neither the name nor the concordant
  protected field was found in the searchable text of the
  [July 1944 Naval Reserve register](https://archive.org/details/registerofcommis144unit).
  Poor OCR and edition coverage preclude a negative service finding.
  The six-digit field was not treated as an enlisted Army identifier.
- **Richard A. Newsham:** the later geographer is a candidate,
  not a verified pre-OSS match. The postwar record supplies no
  individual wartime appointment or preceding employer. The
  documented Civil Aeronautics Board work of Margaret Newsham does
  not belong to the indexed Barbara W. Newsham.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a logged research attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original personnel-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,987 (8.3023%) |
| Requires archival review | 12,449 |
| Negative-protocol dispositions | 664 |
| Negative dispositions with one nonplanned log | 298 |
| Known commissioned within the one-log group | 32 |
| Possible-duplicate groups | 718 |

Verified-person totals stayed constant because Neumann already
counted in both totals. A source inspection does not certify the
full research protocol. The [coverage report](research_coverage.json)
lists all statuses and confidence counts. The next one-log
all-personnel row is Box 559, page 341, row 44; the first known
commissioned row is page 342, row 6.

Apply to a writable Batch 1293 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box558-recheck_batch-1294_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **16** additional unique review logs, **six**
claims (two high, four medium) and **17** claim-to-source links.
All **948** Python tests passed. SQLite integrity, foreign keys,
printed fields, source-to-person relationships and existing
Neumann claims were checked. The public site was not redeployed.
