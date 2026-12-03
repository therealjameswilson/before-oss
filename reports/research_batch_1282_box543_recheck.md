# Batch 1282: Box 543 earlier employment and service

All **18** negative dispositions with one actual research log in
Box 543 were rechecked on December 2, 2026 (New York local date).
The batch documents an earlier employer for one person, adds
occupation-only findings for three, routes three to identity review,
and routes eleven to original records. No personnel jacket was
examined. Planned placeholders in the prior logs were not counted
as research.

## Edgar Ansel Mowrer: Chicago Daily News and separate government work

The [Library of Congress chronology](https://findingaids.loc.gov/repositories/19/resources/2691)
identifies Mowrer as a **Chicago Daily News** war correspondent
in 1914 and head of its Paris bureau in **1933–1940**. The
[November 2, 1941 diplomatic telegram](https://history.state.gov/historicaldocuments/frus1941v05/d784)
records Mowrer reporting from China; the State Department's
editorial footnote identifies him with the same newspaper. This documents
earlier employment without assuming uninterrupted tenure or that
leaving the Paris bureau meant leaving the newspaper.

The [Washington Registry finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=96),
RG 226 Entry 210, WN#13146, identifies his December 3, 1941 report
to Donovan on a Far East mission. The [National Archives chronology](https://text-message.blogs.archives.gov/2021/07/08/william-j-donovan-and-the-establishment-of-the-office-of-the-coordinator-of-information-july-1940-july-1941/)
confirms that COI existed at the time. This is a qualified
government-reporting assignment, not evidence of a COI payroll
appointment or of a transfer to OSS.

The manuscript collection gives a 1942 deputy directorship at the
**Office of Facts and Figures**, which [NARA dates](https://www.archives.gov/research/foreign-policy/related-records/rg-208)
as a predecessor consolidated into the Office of War Information
on June 13, 1942. The collection separately lists an **Office of War
Information** deputy directorship in 1942–1943 and 1944 resignation
papers. Neither tells us when Mowrer was first appointed by OSS.
The renewed request is for the signed WAE engagement and the dated
sequence, not a guessed department-to-department transfer.

## Major John F. Moynahan and the Army categories

The [National Museum of Nuclear Science & History chronology](https://ahf.nuclearmuseum.org/ahf/profile/john-francis-moynahan/)
dates Moynahan's active-duty call to **May 25, 1942** and names his
wartime Army Air Forces and OSS service. It does not identify his
unit on the call date or the one immediately before OSS. Boston
College remains education. A 1940 Newark reporter candidate is not
linked to the indexed officer.

The [pinned Army extract](https://catalog.archives.gov/id/1263923)
matched exact names and nonshared printed references for three more
people. The cited manual pages were visually checked.

| Person | Army entry | Recorded civilian category |
| --- | --- | --- |
| Chin M. Mow | July 22, 1941 | [Laundering, cleaning, dyeing or pressing apparel and other articles](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |
| James T. Moy | April 12, 1944 | [Student](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304) |
| Carl J. Moyes | November 3, 1942 | [Chauffeur or bus, taxi, truck or tractor driver](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174) |

The categories name neither companies nor schools. Mow's card
predates formal establishment of OSS but not COI. The other dates
are known recording dates, not proof that the categories preceded
those individuals' first OSS assignments.

## Remaining checks and archive routes

The [French resistance inventory](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_M.pdf#page=1117)
lists Fernand François Alfred Mousis, a plausible candidate for the
indexed lieutenant, pending an independent signed record linking
the two. Leonidas Mousetis and Leon L. Moye have unbridged Army
name leads. Thérèse Mouzon's documented 1943 OSS-linked network
context does not supply earlier work. No candidate is assigned a
profession or employer by similarity alone.

Use Entry A1-224, Box 543,
[page 332](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=332)
or [page 333](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=333).
Gaston Mousis and Dorothy M. Moyingan have location
**230/86/37/02**; the other 16 selected rows have **230/86/37/03**.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 789 |
| Verified affiliation | 1,970 |
| Requires archival review | 12,363 |
| Negative-protocol dispositions | 904 |
| Negative dispositions with one nonplanned log | 538 |
| Known commissioned within the one-log group | 69 |

Apply to a writable Batch 1281 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box543-recheck_batch-1282_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replayed imports added **18** unique logs and **nine** claims (two
confirmed, two high and five medium). All **912** Python tests,
SQLite integrity and foreign keys passed. No printed values,
person-to-row memberships or canonical organization details changed.
The [coverage report](research_coverage.json) lists exact confidence
and disposition totals. The next cases are Box 544, page 333, row 9
for all personnel and row 11 for the commissioned scope. No site
redeployment was made for this batch.
