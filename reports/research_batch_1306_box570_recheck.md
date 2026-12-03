# Batch 1306 — Box 570

Reviewed December 3, 2026. The [original NARA index page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=348)
places all 26 rows in Box 570 at **230/86/37/07**, printed rows **16–41**.
Added documentary outcomes for **23** profiles, including the **20**
with one log behind a negative-protocol disposition. The three
already-documented profiles (Takashi Ohta, Leif Oistad, Louis A.
Ojibway) retain their previous findings. The abbreviated ASN notes on
the Fred K. and Mary N. Okamoto rows are notes, not full service
references; they were not used to force a match.

## Evidence accepted and held apart

- **Warren Alfred Ogren:** his obituary places work in the **Civilian
  Conservation Corps** before entering the Army in 1942 and says he
  joined OSS while in the **U.S. Army**. The matched reserve card dates
  to **November 4, 1942** and supports the Army identity. CCC is recorded
  as earlier civilian work in a named work program, not necessarily
  his last civilian employer. The Army is the explicitly documented
  affiliation at OSS entry; the last unit, active-duty date and
  transfer date are unknown. University of Wisconsin attendance
  remains a separate, qualified student claim without a campus or
  dates. [Obituary](https://www.dignitymemorial.com/obituaries/hayward-wi/warren-ogren-4928791);
  [NARA records of the CCC](https://www.archives.gov/research/guide-fed-records/groups/035.html).
- **Tito U. Okamoto:** his exact matched card records Army entry on
  **April 9, 1941**, before COI and OSS. The same record gives
  **photographers** as a civilian category, not a named workplace. A
  military language-school registry lists Uyeoka Tito Okamoto in the
  **December 1942** Camp Savage class. The roster doesn't establish
  graduation or an OSS transfer from the school.
  [Military Intelligence Service Language School registry](https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=112);
  [corroborating wartime service mention](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.020_%2313_Mar_31_1945.pdf#page=2).
- **Louis Oguss:** the name and nonshared reference agree, but two
  Army cards disagree on entry date (**October 4, 1940** versus
  **October 23, 1942**), occupation and birth-year fields. Both dates
  appear in a conflict claim, not as affiliations. A 1944 union
  correspondence finding aid is not proof of union employment.
  [Hugo Gellert papers, correspondence](https://sirismm.si.edu/EADpdfs/AAA.gellhugo.pdf#page=12).
- **Junichiro Oishi:** the August 1942 *Tulare News* lists a
  same-name playground recreation leader; a 1943 Army screening
  list adds Alfred to the forenames and records suitability, not
  enlistment. The recreation role is qualified: identity remains
  probable, paid or volunteer status is unverified, and confinement
  itself is not an affiliation entered as work. No first OSS date
  is known. [Tulare News, image 16](https://downloads.densho.org/ddr-densho-197/ddr-densho-197-31-mezzanine-7f4094b9c2.pdf#page=16);
  [Army screening list](https://www.the442.org/images/RG389b1740f1_1a.pdf#page=22).
- **Patrick Hudson O’Hanlon:** the [1947 Gazette award notice](https://www.thegazette.co.uk/London/issue/37909/supplement/1313/data.pdf)
  supports the Intelligence Corps rank, but not its start date or
  the beginning of the OSS liaison. The 1957 Foreign Office role
  isn't projected backward. Matching Army records for Edward C.
  O’Hara, James F. O’Hara and Ole P. Oines document Army or reserve
  entry, not immediate OSS predecessors. Occupation code 993 remains
  undefined; financial-institution clerical work and automobile
  manufacturing are categories, not named employers.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Original printed rows linked | 23,978 / 23,978 |
| Active people with source inspection and archival assessment | 23,933 / 23,933 |
| Logged original personnel-file reviews | 8 |
| Profiles with verified employment or self-employment | 794 (3.3176%) |
| Profiles with a verified affiliation | 2,007 (8.3859%) |
| Profiles currently flagged for archival review | 12,537 |
| Negative-protocol dispositions remaining | 445 |
| Negative dispositions with one nonplanned log | 79 |
| Known commissioned within that one-log group | 0 |
| Citation records / unique documents | 13,985 / 8,481 |

Ending the known-commissioned **single-log negative** backlog is not
completion of commissioned research: profiles in other statuses and
any indeterminate classifications still need review. Next single-log
entry: **Box 571, page 348, row 42**. For exact status and confidence
distributions, see [research coverage](research_coverage.json).

On a writable copy of Batch 1305:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box570-recheck_batch-1306_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

Two imports produce only **23** new attempt logs, **13** new
affiliations, **14** claims (3 high, 10 medium and 1 conflicting),
**35** claim-source links, **21** citation records covering **15**
newly represented documents, and one new historical organization.
SQLite integrity, foreign keys, immutable printed fields and row
membership, scoped protected-field redaction, all seven automated
checks across the 200-profile sample, and **988** Python tests passed.
No original personnel jacket was reviewed in this batch. The [Batch
1300 public website release](release_batch_1300.md) was not redeployed.
