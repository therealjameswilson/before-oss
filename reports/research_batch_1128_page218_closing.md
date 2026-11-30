# Batch 1128 — page 218 first-review closure

All **46** printed rows have saved first reviews, including **42** added after
the opening checkpoint. Of the 46, **2** have verified employer status, **3**
have a documented earlier employer, **5** have occupation-only status, **24**
need identity review, **5** need temporal review, and **7** require archival
review. The printed page was visually checked. No original personnel folder
was pulled as part of this batch.

- **John Howley:** The [1937 district court opinion](https://www.leagle.com/decision/193799918fsupp9811739)
  identifies him with Donovan, Leisure, Newton & Lumbard. The
  [1941 Supreme Court opinion in the same litigation](https://www.govinfo.gov/content/pkg/USREPORTS-313/pdf/USREPORTS-313-354.pdf)
  names Howley and Donovan; [Princeton's memorial](https://www.princeton.edu/~paw/archive_new/PAW00-01/11-0307/memorials.html)
  describes Howley's move from the law firm into OSS. The last civilian
  employer is documented; the immediate military sequence is not. Counsel
  for a litigant is not the same as an employee of that litigant.
- **Quincy Howe:** The [September 1941 WQXR program guide, reproduced by
  WNYC](https://www.wnyc.org/story/318348-commandments-commentators/),
  records both the station's news commentary and Howe's editorship at
  Simon & Schuster. Neither job is labeled as his final pre-OSS position.
- **Harry Eugene Hoy:** The [University of Illinois register](https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister193940univ/annualregister193940univ.pdf)
  (printed p. 33) gives his geography assistantship and February 1940
  resignation. A Michigan lead and the intervening chronology remain open.
- **George Locke Howe:** A [signed 1938 drawing](https://tile.loc.gov/storage-services/master/pnp/habshaer/va/va1200/va1240/data/va1240cap.pdf)
  and the [Washington Post obituary](https://www.washingtonpost.com/archive/local/1977/06/21/george-locke-howe-architect-dies/d73f99ad-7fc4-4371-97f1-e7427f76d63d/)
  support architectural work in Washington without borrowing the career of
  the namesake architect or inferring a named firm.
- **Siegfried Höxter and Harry Paxton Howard:** Earlier academic affiliations
  in Montpellier and Lyon remain qualified; a [wartime OSS document](https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf)
  supports Höxter's identity, not his university appointment terms.
  A [1940 contributor biography](https://pacificaffairs.ubc.ca/files/2011/07/Volume13.pdf)
  describes Howard as a journalist in China but does not establish a named
  employer or when he entered OSS.
- **Army observations:** Three dated civilian occupations do not identify
  employers. Two student observations explicitly leave the school and
  proximity to OSS service unknown. Conflicting and undercorroborated
  candidates remain separate. Neither similar names nor a shared box
  suffices for a merge.

## Student-code citation correction

The [Army's Change 11 to TM 12-310, August 28, 1942](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304)
explicitly gives code 992 as Students (PDF p. 304, printed p. 284).
The cited supplemental instructions are from November 1945 and May 1947;
references to a May 1943 rule at those locators were incorrect. The
correction updated **18 claim records, 6 affiliation notes, 3 identity
notes, 3 source locators and 5 link locators**, adding **20** claim-level
citations to the amendment. It did not overwrite historical search logs
or automatically promote previously held candidates.
This release revises **45** profiles on page 218 and **44** older profiles
whose claim citations or identity notes reflect the correction. It adds
or removes no person profile.

## Coverage

- **23,978/23,978** linked source rows and **23,933** active person
  entities, including provisional identities; **714** possible duplicate groups.
- **20,976 (87.6447%)** have a saved attempt; **2,957** await a first review.
- **659 (2.7535%)** have a verified named employer, and **1,501 (6.2717%)**
  have a verified affiliation.
- **19,685 (82.2504%)** have an archival follow-up assessment; **11,336**
  are specifically marked as requiring archival review.
- **10,248** citations across **6,024** unique documents. Across all claim
  types: **2,096** confirmed, **6,337** high, **3,999** medium, **531** low,
  **509** conflicting and **5** unresolved.

Resume from the private `batch1128-page218-closing.sqlite` or, from the
page 218 opening checkpoint with Army candidates present, replay:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page218-army_batch-1128_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1128_page218_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page218-careers_batch-1128_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1128_page218_hoxter.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page218-closing_batch-1128_2026-11-30.json
python3 -m scripts.reconcile_army_student_citations --db /absolute/path/to/working.sqlite --apply
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
