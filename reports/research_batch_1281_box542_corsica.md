# Batch 1281: Box 542 and the Corsica OSS personnel board

This batch rechecked **17** negative dispositions with one actual
research log in Box 542. Three cases had planned placeholders and
one completed prior log; the placeholders did not count as research.
The batch also documented three other officers and corrected one
already verified civilian profile. Sources were inspected on
December 1, 2026 (New York local date); the checkpoint was verified
on December 2.

## A dated Army pathway and three civilian workplaces

The [May 1, 1944 OSS personnel board minutes](https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=4)
in the Hoover Institution's Goodfellow files record the careers below.
All four matching decisions used a private comparison of the printed
officer references. Numbers are withheld from project outputs.
If the PDF does not open, use the [Goodfellow papers finding aid](https://oac.cdlib.org/findaid/ark:/13030/tf1j49n4tz/)
and request the document marked HIA-GOODFELLOW-4-A-9-6-2.

| Person and source item | Evidence | Still open |
| --- | --- | --- |
| **Mario V. Motola**, VIII, Box 542 | Army entry January 1941, officer candidate school graduation August 1942 and assignment to OSS August 1943. An independently matched [New York State roster](https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-m) dates his earlier Headquarters Troop, 51st Cavalry Brigade entry to December 1939. His January 1941 Army record gives office machine operator as a civilian category. | Last parent unit, named civilian employer and specific officer candidate school. |
| **Kermit N. Haseley**, II, Box 318 | The minutes call the officer Kermit H. Hasley and identify his civilian work promoting **Hearst newspapers**. The protected reference and given name support the match despite the two spelling differences. | Which newspaper, exact dates and correct expanded middle name. |
| **Gerard S. Napoletano**, XI, Box 551 | Civilian occupational analyst for the **U.S. Employment Service**. Army entry April 1942 and OSS assignment April 1943. | Local office, appointment dates and whether another job intervened. |
| **George A. Stapleton**, I, Box 738 | Five years as recorder for the **Clerk of the Courts of Detroit**, after managing his own advertising and promotion business. | Specific court jurisdiction, year-by-year tenure and the business's name. |

The three civilian workplaces are documented earlier jobs, not
unqualified last employers or OSS transitions. The military roster's
administrative end date is not treated as the duration of Motola's
earlier National Guard posting. The [Army manual](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171)
identifies the occupational category without a workplace.

## Two Rhoda filings and a corrected timeline

The [Library of Congress chronology](https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms008041/ms008041.pdf#page=5)
records Rhoda Métraux's 1942–1943 Committee on Food Habits employment,
1943 fieldwork in Mexico, and 1943–1945 OSS planning-staff service.
The employment remains confirmed for **Rhoda Metraux**, P-4, Box 520,
as does earlier Oxford University Press work. The same chronology
does not explicitly say she transferred from the committee to OSS or
that it was her final civilian role. The original claim and affiliation
IDs are retained with corrected language and neither transition flag
set. Her 1934 Vassar degree is entered as education, not employment.

The PDF distinctly prints **Rhoda Motraux** in Box 542, with no grade.
Both printed rows and profile memberships remain separate. A signed
reference from one file to the other or other record-level proof is
still needed before merging the profiles or copying the work history.

## Other outcomes and archive routing

In the [Army extract](https://catalog.archives.gov/id/1263923),
Frank P. Motisi's December 1, 1942 entry gives a broad printing or
publishing category, and George L. Mott's January 22, 1943 entry
gives secretary. Both have nonshared numeric matches. Neither entry
identifies an employer or verifies the civilian role's relation to
the first OSS posting. May Mott-Smith's same-name art exhibition
lead and Thomas T. Moulton's same-name film credit are not OSS
identity links.

Within Box 542, two profiles now have occupation-only findings, seven
need identity review and eight require original records, including
Motola for the remaining gaps. Use Entry A1-224,
[printed page 332](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=332),
Box 542, location **230/86/37/03**, except **Robert S. Moth** at
**230/86/37/02**. Compare the possible Motraux variant with Box 520,
location **230/86/36/07**. No original OSS personnel jacket was
reviewed for this batch.

## Checkpoint and replay

| Measure | Working total |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with a documented source inspection | 23,933 / 23,933 |
| Active profiles assessed for archival follow-up | 23,933 / 23,933 |
| Active profiles with a logged original-file review | 8 |
| Verified employment or self-employment | 788 |
| Verified affiliation | 1,968 |
| Requires archival review | 12,352 |
| Negative-protocol dispositions | 922 |
| Negative dispositions with one nonplanned log | 556 |
| Known commissioned within that one-log group | 73 |

Apply to a writable Batch 1280 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box542-corsica_batch-1281_2026-12-01.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay added 21 unique attempt logs and ten claims, and revised
one existing claim. SQLite integrity, foreign keys, printed row
content and memberships passed comparison. None of the ten
non-empty protected fields is present in the batch or this report.
All **909** Python tests passed. The [coverage report](research_coverage.json)
has exact claim confidence and review status totals. A documented
inspection is not evidence that the full research protocol is
complete. Next: Box 543, page 332, row 28 for all personnel or
row 29 for commissioned personnel. The site was not redeployed.
