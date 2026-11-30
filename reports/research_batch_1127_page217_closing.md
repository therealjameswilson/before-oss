# Batch 1127 — page 217 first-review closure

All **46** printed rows now have a saved first review. The records are
not all resolved: of the 46, two are completed with predecessor or
affiliation evidence, two have verified named employers, three have
documented earlier employers, six have occupation only, 23 need
identity review, one needs temporal review, and nine require archival
review. The page projection was compared against the rendered master
index. The work did not include inspection of the original folders.

- **Lawrence R. Houston:** A [CIA career summary](https://www.cia.gov/readingroom/docs/CIA-RDP75-00001R000200120043-6.pdf)
  gives White & Case as his civilian law practice from September 1939
  through February 1943 before he entered the Army in March. In his
  [1991 Senate testimony](https://www.intelligence.senate.gov/wp-content/uploads/2024/08/sites-default-files-hearings-102894.pdf),
  he recalled receiving OSS orders just before graduation from the
  Army Judge Advocate General’s Officer Candidate School. The testimony
  and CIA nomination agree on the sequence; they do not establish an
  exact date. The military school was not a civilian employer.
- **Harold B. Hoskins:** A [Foreign Service Journal announcement](https://afsa.org/sites/default/files/fsj-1955-04-april_0.pdf)
  and a named obituary identify earlier employment with Cannon Mills.
  An [August 1942 State Department telegram](https://history.state.gov/historicaldocuments/frus1942v04/d20)
  identifies the same officer and reports prior State Department
  service. Neither identifies the formal OSS transition date or proves
  Cannon Mills was his final civilian employer.
- **Richard C. Hottelet:** The [March 1941 diplomatic telegram](https://history.state.gov/historicaldocuments/frus1941v02/d545)
  places him at United Press in Berlin; [a NARA archivist’s review](https://text-message.blogs.archives.gov/2014/12/23/richard-c-hottelet-government-employee/)
  documents later Office of War Information work. That was a separate
  agency. The OSS index inclusion does not establish OSS employment.
- **Jayne House:** The [May 28, 1942 newspaper caption](https://www.clinton-county.org/Archive/ViewFile/Item/3032)
  places Red Cross work before she volunteered for the Women’s Army
  Auxiliary Corps. It establishes affiliation, not its pay terms or
  her exact OSS predecessor. The [Trail Smelter award](https://legal.un.org/riaa/cases/vol_III/1905-1982.pdf)
  documents Jan Frans Hostie’s role as chair; the link to indexed Jan
  Hostie remains qualified and excluded from default counts.
- **Army evidence:** Six dated occupation observations do not name
  employers. Birth-year evidence distinguishes James L. Houghteling Jr.
  from an older banker of the same name and suffix. Four identity holds
  and two post-OSS civilian codes are not treated as earlier work.
- **Index and chronology:** Both original Hideo Hoshide filings now
  resolve to one person; the alternate profile route redirects. Charles
  W. Hostler’s Army Air Forces assignment stays separate from his UCLA
  student status. The Hotaling and Nancy House filings stay separate;
  Ann Battie Horvitz’s known college has no verified pre-OSS date.

## Coverage

- **23,978/23,978** linked index rows, **23,933** active people,
  and **714** possible duplicate groups.
- **20,931 (87.4566%)** with a saved attempt; **3,002** still await
  first review. This is not a count of completed research protocols.
- **655 (2.7368%)** with a verified named employer and **1,493
  (6.2382%)** with a verified affiliation.
- **19,642 (82.0708%)** assessed for archival follow-up, **11,329**
  specifically requiring it. Assessment does not mean a file was pulled.
- **10,203** citations across **5,993** documents. All claim types:
  **2,096** confirmed, **6,322** high, **3,995** medium, **531** low,
  **509** conflicting and **5** unresolved.

Resume from private `batch1127-page217-closing.sqlite`. To replay from
the page 217 opening checkpoint with Army candidates present:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page217-careers_batch-1127_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page217-army_batch-1127_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1127_page217_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page217-closing_batch-1127_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
