# Batch 1295: Box 559 Army enlistment and War Labor Board evidence

Rechecked **14** negative dispositions with one nonplanned log and
made one additional documentary review for **Osgood M. Nichols**.
Five of the 14 require original-file research, six need identity
review, one needs temporal review, and two have occupation-only
results. All 15 reviewed filings are in **Box 559, location
230/86/37/05**, on [page 341](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=341)
or [page 342](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=342).

## One dated Army enlistment

**Richard Nicholas** enlisted in the U.S. Army on January 15, 1941,
before COI and OSS. The compatible name and nonshared protected
reference link the [Army card](https://catalog.archives.gov/id/1263923)
to the index filing. The card does not identify a unit immediately
before OSS, a transfer date or a civilian employer. The
[Library of Congress collection](https://www.loc.gov/item/afc2001001.53752/)
listing Richard Nicholas under Names documents the Army history of
its subject, Robert Rosenblatt, not Richard Nicholas.

| Indexed name | Army record date | Civilian category |
| --- | --- | --- |
| Paul B. Nicholas | October 29, 1942 | Radio and phonograph manufacturing |
| Richard Nicholas | January 15, 1941 | Motor vehicle mechanic or repairer |
| Calvin J. Nichols | January 20, 1944 | Manager or official, not elsewhere classified |

The [official code list](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
supplies the categories, not a workplace or dates of employment.
Only Richard's card predates formal OSS creation. The
[smokejumper obituary](https://www.legacy.com/us/obituaries/name/paul-nicholas-obituary?pid=194108595)
names **Paul Anthony Nicholas**; that person's work and service
are not attributed to the indexed **Paul B. Nicholas**.

## Osgood Nichols: public-information work documented by May 1942

The [May 1942 Office for Emergency Management handbook](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=43)
identifies **Osgood Nichols** as the War Labor Board's contact
for information on labor disputes. The
[March 1943 handbook](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/pdf/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.pdf#page=10)
lists him as Director of Public Information. This later title
is not applied to the earlier date. The existing evidence for
the preceding National Defense Mediation Board and Wage and
Hour Division remains separate. Neither handbook gives the middle
initial **M** or establishes the individual OSS accession, so the
association stays **qualified**, not a verified direct predecessor.

## Printed details preserved

- **Estelle K. Nichnowiitz** retains the visible double-i spelling.
  The **Nichnowitz** cemetery lead is not a wartime identity match
  or a basis for replacing the name.
- **Elizabeth G. Nichols** has the printed note **also AS**.
  Its meaning or destination remains unverified.
- **Robert C. Nicholas** (four-digit field) remains separate
  from the adjacent **Capt. Robert Nicholas** (six-digit field).
  The short fields for the captain, Raymond A. Nichols and
  Robert B. Nichols are not eligible for the enlisted comparison.
  The [1945 Army Register](https://archive.org/details/officialarmyregi1945unit)
  did not establish a concordant officer reference. A non-hit is
  not evidence of absence of service.

## Checked working totals

| Measure | Working total |
| --- | ---: |
| Printed rows linked | 23,978 / 23,978 |
| Active profiles with a documented research attempt and source inspection | 23,933 / 23,933 |
| Profiles assessed for archival follow-up | 23,933 / 23,933 |
| Logged original-file reviews | 8 |
| Verified employment or self-employment | 790 (3.3009%) |
| Verified affiliation | 1,988 (8.3065%) |
| Requires archival review | 12,454 |
| Negative-protocol dispositions | 650 |
| Negative dispositions with one nonplanned log | 284 |
| Known commissioned within the one-log group | 29 |

A documented inspection does not certify the full research
protocol. The [coverage report](research_coverage.json) gives all
status and confidence counts. The next one-log all-personnel
filing is Box 560, page 342, row 20; the first known
commissioned filing is row 32.

Apply to a writable Batch 1294 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box559-recheck_batch-1295_2026-12-02.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Replay retained **15** additional unique review logs, **five**
claims (one high, four medium) and **18** claim-to-source links.
All **951** Python tests passed. SQLite integrity, foreign keys,
printed fields and source-to-person membership were checked.
No original jacket was newly reviewed. The public site was not redeployed.
