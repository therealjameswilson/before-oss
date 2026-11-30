# Batch 1129 — page 219 first-review closure

All **46** printed rows have a saved first review, including **44** since the
opening checkpoint. One has a verified earlier named employer, seven have
occupation-only status, 21 need identity review, seven need temporal review,
nine require archival review, and one has a recorded identity conflict. The
printed name columns were visually checked. No physical file was pulled and a
saved first review does not mean the full research protocol is complete.

- **Eugene A. Hubbell:** The [May 1944 OSS board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=14)
  agrees with the commissioned filing's protected comparison field and names
  his prior leadership of Rockford police communications. [August 1941
  Radio News](https://www.worldradiohistory.com/Archive-Radio-News/40s/Radio-News-1941-08-R.pdf)
  independently places him in the job, and the [county forest preserve
  history](https://www.dupageforest.org/hubfs/News/Documents/Conservationist/conservationist-2013-fall.pdf?t=1521119206632)
  names the police department. Neither the end date nor an exact transfer from
  that job is established. The ungraded same-name filing remains unresolved.
- **Duane Hudson:** The [February 1942 London Gazette](https://www.thegazette.co.uk/London/issue/35465/supplement/894/data.pdf)
  documents his British Army General List standing. [Malcolm Atkin's historical
  appendix](https://www.academia.edu/35641341/Section_D_for_Destruction_Forerunner_of_SOE_Appendix_2_Officers_Agents_and_Contacts_of_the_Secret_Intelligence_Service)
  reports earlier work for Selection Trust Group and a later role at an
  antimony mine. The earlier company claim is qualified; no payroll link to
  the later mine or transfer to the U.S. OSS is inferred. Antimony is not oil.
- **François Huet:** The [Musée de la Résistance chronology](https://www.museedelaresistanceenligne.org/media.php?expo=&media=5562)
  documents his earlier French Army assignments alongside General Gamelin and
  with the 1er GRDI. A [separate Allied liaison account](https://museedelaresistanceenligne.org/media7570-Li-Operational-Group-i-Justine-dans-le-Vercors)
  establishes contact with OSS in June 1944 without establishing OSS employment.
- **Army observations:** Seven dated occupational categories and one qualified
  student observation name no employers. Two matches for Andrew Hricak and
  Harry J. Huc are dated after OSS dissolved and do not establish earlier work.
  Five seven-digit index fields were checked against the original NARA bulk
  file, accounting for left padding: Hricak's name agrees, Carl Huber's
  comparator reads Hubert, and three yielded no exact comparison. This bounded
  scan does not assert that those personnel never served. Peter K. Hristov
  and Peter A. Christoff share a protected field; neither a merge nor an
  occupation was assigned to the Hristov filing.
- **Open leads:** The [University of Washington inventory](https://static.lib.uw.edu/static/public/specialcollections/findingaids/2956-002.pdf)
  identifies John Richard Huber's 1941–45 economic and intelligence work. It
  does not prove that the shorter Richard Huber filing is the same person or
  establish a pre-OSS employer. Both profiles remain separate and grouped for
  follow-up. The University of Illinois entry for Hale Holden Huddleston
  dates from 1949, not before OSS. The Hudgens/Hudgins filings were not merged.

## Coverage

- **23,978/23,978** linked index rows; **23,933** active person entities,
  including unresolved identities; **715** possible duplicate groups.
- **21,022 (87.8369%)** with a saved attempt; **2,911** await first review.
- **660 (2.7577%)** with a verified named employer; **1,505 (6.2884%)**
  with a verified affiliation.
- **19,723 (82.4092%)** assessed for archival follow-up, with **11,345**
  specifically requiring it.
- **10,278** citations across **6,046** unique documents. Across all claim
  types: **2,097** confirmed, **6,349** high, **4,004** medium, **531** low,
  **509** conflicting, and **5** unresolved.

Resume from the private `batch1129-page219-closing.sqlite` checkpoint,
or replay into a copy of the page 219 opening database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page219-army_batch-1129_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1129_page219_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page219-careers_batch-1129_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page219-closing_batch-1129_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
