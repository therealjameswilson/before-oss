# Batch 1278: Allied commands, the COI transition, and Box 529

The **five** Box 529 negative dispositions with one nonplanned log
received another documented inspection and more precise file requests.
The batch also reviewed **eight** other profiles, adding **eleven**
cited findings. No original personnel jacket was directly inspected.

## Bohus Miroslav: Bedřich Neumann's earlier assignments

The [Military History Institute Prague biography](https://www.vhu.cz/pred-ctyriceti-lety-zemrel-general-neumann-ucastnik-tri-odboju/)
gives **Bohuš Miroslav** as the wartime cover name of **Bedřich Neumann**.
The [Czech Ministry of Defence history](https://mocr.mo.gov.cz/assets/multimedia-a-knihovna/publikace/utvary-zarizeni/09-srdce-armady---2---rozrirene---ce.pdf#page=45)
dates the appointments. The printed index name and rank are preserved;
the person is classified as an Allied commissioned officer, not an
American lieutenant general. No direct transfer from an Allied command
into OSS is established.

| Dated assignment | Institution |
| --- | --- |
| 1935–39, division commander | Czechoslovak Army, 5th Division, České Budějovice |
| 1940, chief of staff | Czechoslovak Military Administration in Paris |
| June 1940, division commander | 1st Czechoslovak Division in France, at Agde |
| 1940–42, brigade commander | 1st Czechoslovak Mixed Brigade in Britain, renamed the Independent Brigade in July 1941 |

The ministry volume and institute biography give **June 13** and
**June 14**, respectively, for the Agde appointment. The database keeps
both citations, records the month rather than choosing a day, and
does not turn the final dated brigade command into an immediate
pre-OSS posting. Pull the Box 529 jacket and Allied liaison material
to establish the nature and date of the OSS association.

## Sylvester C. Missal: government assignment before OSS

The CIA's [institutional history, printed p. 33](https://www.cia.gov/static/38233029d79c8b5f44b7ca3f85b5b39d/Fighting-Doctors-of-OSS.pdf#page=15)
puts Missal among the recruited physicians supporting the
**Coordinator of Information** in May 1942. The
[National Archives timeline](https://www.archives.gov/research/military/ww2/oss/timeline)
dates the OSS succession to June 13, 1942. The COI role is the
documented immediate predecessor assignment, supported by the close
succession rather than a discovered transfer order. His appointment
as OSS chief surgeon came in March 1943, not May 1942. No earlier
civilian employer is named. Request historical appointment and
employment papers, not clinical records.

## Army categories and follow-up requests

The pinned [Army file](https://catalog.archives.gov/id/1263923) supplies
six exact nonshared name-and-reference matches amongst people already
in archival review. The relevant codebook pages and standard/reserve
layout were checked. These are period civilian categories, not exact
jobs, school affiliations or an established first-OSS sequence.

| Person | Army entry | Civilian category |
| --- | --- | --- |
| Miguel A. Miro | March 16, 1943 | Barber, beautician, or manicurist |
| Edward F. Mischler | September 7, 1942 (reserve) | Student |
| Joseph W. Missenda | April 1, 1943 | Student |
| Denis M. Mitchell | August 10, 1943 | Student |
| Earl L. Mitchell Jr. | March 9, 1943 | Student |
| Mack C. Mitchell | May 26, 1943 (reserve) | Salesperson |

For the five other cases, use RG 226, Entry A1-224, Box 529,
location **230/86/37/01**. Separate Walter P. Mischuk from the
younger Walter Daniel namesake; the exact Army comparison gave
no match. Do not attach Harvey G. Misenheimer's later directory
role to Harvey N. or Bernard Mishkin's anthropology career to
Harold. Preserve **II** in Andrew S. Mitchell's printed name and
**Caf-5** for Barbara B. Mitchell; request signed name, chronology
and employment forms for both. The selected name and grade columns
on printed pages 323–324 were visually checked separately from
protected fields.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 785 |
| Verified affiliation | 1,964 |
| Requires archival review | 12,333 |
| Negative-protocol dispositions | 976 |
| Negative dispositions with one nonplanned log | 610 |
| Known commissioned within that one-log group | 82 |

Apply to a writable Batch 1277 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box529-recheck_batch-1278_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

See the [coverage report](research_coverage.json) for exact statuses
and confidence counts. A source inspection does not complete the
research protocol or substitute for an original file.

Replay left **13** unique attempt logs and **eleven** claims (five high
and six qualified medium), without changing printed source fields or
person-source membership. The existing COI organization record was
reused. None of the eight populated protected values appeared in the
new evidence or report. SQLite integrity and foreign-key checks and
all **899** Python tests passed. Next up is page 331, Box 540, row 1
for all personnel or row 2 for the commissioned selection. The
public site was not redeployed.
