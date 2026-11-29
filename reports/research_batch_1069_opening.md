# Batch 1069 opening checkpoint: Esson Gale and Herman Fussler

Reviewed November 29, 2026 (America/New_York). This is the next research
checkpoint in SQLite and is not part of the Batch 1068 public snapshot.

- Page 159, row 40, Box 258 indexes Esson M. Gale. The
  [NARA Entry 210 inventory](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf)
  separately names his China-era file, WN 14549. A contemporary
  [American Political Science Review notice](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8301FBDE1B66653438A44640E145C482/S0003055400043719a.pdf/personal_and_miscellaneous.pdf)
  explicitly records the University of Michigan acting professorship in
  1940–41, distinct from a later appointment there.
  [The University of Zurich chronology](https://www.e-aoi.uzh.ch/apps/china-west/entities/24252)
  and [U.S. Naval Institute author biography](https://www.usni.org/people/esson-m-gale)
  corroborate earlier Berkeley faculty and Chinese Salt Revenue
  Administration roles. The latter also lists Northwestern in 1940–41;
  it does not establish the sequence or Gale's last civilian employer.
- The 1941 Coordinator of Information consultancy is a separate
  government assignment. [Maochun Yu's study](https://www.everand.com/book/362571466/OSS-in-China-Prelude-to-Cold-War/290461000)
  and the [Korean archival introduction](https://db.history.go.kr/modern/level.do?levelId=ij_012_%241exp)
  support the appointment. The exact individual transition to OSS is
  not established, so no immediate flag is set. A July 1942 OSS memo
  found in discovery concerns a different proposed OWI transfer;
  it is not evidence of Gale's employment by OWI.
- Page 159, row 2, Box 256 indexes Herman H. Fussler. The
  [University of Chicago finding aid](https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.FUSSLERHH)
  and [university magazine](https://magazine.uchicago.edu/0104/features/bound.html)
  date the librarian's photographic-reproduction work to 1936. The
  [CIA request log](https://www.governmentattic.org/docs/FOIA_Logs_CIA_1999-2004.pdf)
  names Herman Howe Fussler in an inquiry specifically about OSS records
  (F-2000-01891); that is not a service record. The identity and employment
  claim remain qualified for this index entry and are excluded from
  verified-employer analytics. No transfer or last-employer claim is made.

Recreate with `python3 -m scripts.generate_batch1069_opening_bundle`.
Bundle SHA-256: `8ebef2f75276dd51b0b53a7d13681dd9926bfc4f9429020bf172e1daf168f8f1`.
Ten source records, five affiliations, five claims, 19 claim-source links,
two updated profiles and two first attempts. A disposable two-pass replay
and the canonical import passed SQLite integrity and foreign-key checks.
All 192 Python tests passed, including both targeted tests for this checkpoint.

Working totals: **23,978/23,978 linked rows**, **23,935 active profiles**,
**18,267 attempted (76.3192%)**, **1,284 verified affiliations (5.3645%)**,
**591 verified employers (2.4692%)**, **17,140 archival assessments
(71.6106%)**. There are 5,668 not started, 1,262 in progress and 10,620
requiring archival review, with 33,643 attempt records and 8,561 citations
across 4,851 unique sources. Claims: 2,054 confirmed, 5,773 high, 3,490
medium, 285 low, 480 conflicting and two unresolved.

## Resume

The other 42 previously unstarted entries on page 159 remain for first
review. Preserve the existing Gero von Gaevernitz and Paul H. Gale
dispositions. The bounded Army scan considered 17 eligible rows, with
14 candidate matches, three nonhits, 12 name agreements and two name
conflicts. None was shared. No candidate was advanced and no affiliation
was created by the scan.

Start row 27 with the [Bryant University archival collection](https://digitalcommons.bryant.edu/gaillaguet_war/),
which identifies Raymond L. Gaillaguet with the Class of 1941 and documents
wartime OSS correspondence. Distinguish student status from employment and
keep the separate Raymond Gaillarde row unmerged. This lead has not been
counted as a completed attempt for either entry.
