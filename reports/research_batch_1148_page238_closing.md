# Batch 1148 — page 238 closeout

The last **31** page 238 profiles received individual reviews: four
source-supported chronologies or identities and 27 case-specific
archival referrals. This closes first-review coverage on the page:
**46 of 46** immutable rows and individual profiles. A saved outcome
is not the same as a conclusive identity or a completed research protocol.

## Findings and limits

- **Gunnar Flemming Juncker.** The [Danish forestry journal](https://www.skovbrugsviden.dk/wp-content/uploads/2019/04/DST-3-1994.pdf#page=11)
  supplies the expanded name and British Army captaincy that match
  the original index, as well as a forestry post at Nørlund–Thorstedlund
  (1929–30) and directorship of A/S Junckers Savværk (1932–38).
  The [company chronology](https://www.junckers.com/about/about-junckers)
  corroborates the sawmill founding in 1930; the Danish State
  Railways was a customer, not his employer. His [first-person account](https://slaegtsbibliotek.dk/2024/904575.pdf)
  dates the separate operation and ownership of Overgård from 1938.
  [Aarhus University historical research](https://danmarkshistorien.lex.dk/Flemming_Juncker%2C_1904-2002)
  places him in the Danish section of the British SOE in London in
  1944, but does not establish that he then transferred to OSS.
- **Buford H. Junker.** The [University of Chicago finding aid](https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.JUNKERB)
  describes his youth-study staff role, 1939–40 research on a
  Rockefeller Foundation-commissioned project, and a General
  Education Board fellowship to study at Berkeley (1940–41).
  Study, funding and work on a project are distinct. The finding
  aid labels a staff interval beginning in 1941 as OSS, but OSS was
  formally created in 1942; the intake file should establish the
  precise predecessor, office and dates.
- **Mark L. Kahn.** His [oral history](https://www.naarb.org/interviews/MarkKahn.pdf)
  dates Columbia College graduation to 1942 and describes an
  initial OSS stint, a draft and navigation commission, and a
  return to OSS. A [January 1944 OSS report](https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100470001-2.pdf)
  records Kahn with the Enemy Objectives Unit. The Army stint is
  cited in identity and chronology context only. It was before his
  **return**, not before he first entered OSS. No named civilian
  employer is assigned.
- **John Kachiroubas.** A [declassified January 1945 OSS Athens roster](https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3)
  supplies the W. and naval rating as of the reporting date. The
  record is useful for identity and for requesting the service
  file; it is not evidence of a prior naval posting or employer.
- **Held cases.** The Office of Education's George J. Kabat profile
  and Veterans Affairs' Harry G. Jung profile name pre-Army
  employment for same-name leads, but they are not joined to the
  index without corroborating evidence. The 27 individual referrals
  distinguish those leads, wartime records with different protected
  fields, later appointments, initials-only records and missing
  identification. Robert W. Jurtz stays in the exceptional Box 424.
  No new duplicate merge or no-result-after-protocol decision was made.

The research includes the original printed index and fresh targeted
federal, press and institutional discovery. Name-led Army screening
used the same verified 9,200,232-record payload as the
[documentary checkpoint](research_batch_1148_page238_documentary.md);
it does not convert nonmatching or unnumbered name leads into
identity or employment evidence. The roster, interview and forestry
journal were visually checked in the original scans. The Catalog API
was not used, and actual employment fields or protected numbers
from rejected Army candidates are not included in the public projection.

## Working coverage

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed rows represented and linked | 23,978 / 23,978 | 100% |
| Active profiles with saved research attempts | 21,791 / 23,933 | 91.05% |
| Verified employer | 673 / 23,933 | 2.8120% |
| Broader verified affiliation | 1,572 / 23,933 | 6.5683% |
| Assessed for archival follow-up | 20,517 / 23,933 | 85.7268% |

**2,142** remain without a first review. **11,486** are explicitly in
the archival-review status. The working database records **10,764**
citations, **6,379** distinct source documents, **716** possible
duplicate groups and **649** conflicting profiles. Across all claim
types: **2,099 confirmed**, **6,477 high**, **4,092 medium**, **531 low**,
**509 conflicting** and **5 unresolved**. This closeout adds
**12 high** and **one medium** claim, including two contextual
identity claims that do not feed employer analytics.

The page dispositions are one earlier employer, one verified
employer, one occupation-only finding, nine chronology referrals,
25 identity referrals, eight archival referrals and one conflict.
The terms describe research outcomes, not a guarantee of clearance or
an exhaustive history.

## Verify and resume

All 31 profile IDs, printed row positions and boxes matched the
working queue before import. Repeat imports preserved all durable IDs.
SQLite integrity and foreign keys passed, as did the 200-profile
automated audit and all 611 Python tests. The production site built
25,679 HTML pages and passed all 81 browser checks, including 30
accessibility checks. The compiled public manifest checked 67 assets.
The identifier audit reported zero unexpected boundary matches.

Restore the private `batch1148-page238-closed.sqlite` backup, or
replay these bundles into a copy of the
[documentary checkpoint](research_batch_1148_page238_documentary.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page238-chronologies_batch-1148_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page238-closing_batch-1148_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```

Continue with printed page 239 (46 first reviews pending). Keep the
physical-file referrals active for signed names, duty orders and work
history, rather than assuming the online searches resolved them.
