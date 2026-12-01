# Batch 1252: Page 141 closeout

This checkpoint adds the final **23** documented first inspections on
page 141 and **2** cited findings (**1 high**, **1 medium**). All **46**
printed rows and active profiles on that page now have a documented
first inspection. Unresolved identity and timing questions remain open.

- **John Stefan Fatseas:** A [1935 intercollegiate meet
  record](https://img1.wsimg.com/blobby/go/0cc0cb5d-5e12-4b3a-84f2-ca7233751e66/downloads/79a677df-635a-46b3-881b-ece9471d2d38/1935%20OT.pdf?ver=1787331874471#page=7)
  identifies John S. Fatseas with NYU’s class of 1935. The printed
  initial was checked directly against his [May 1945 OSS
  memorandum](https://www.elia.org.gr/userfiles/pdf_archieve/1945%205-2145%20Peloponnesus%2C%20Dyrrachio%2C%20Helot%2C%20OSS%20Missions%2C%20Fatseas%20%5B8%20pgs%5D%20226-210-WN2329%20%28Admin%29.pdf#page=1);
  the [January 1945 roster](https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3)
  agrees with his civilian designation. This establishes earlier
  educational affiliation, not a degree, employer or an exact OSS start.
- **Norman Farquhar:** The [Army’s historical
  account](https://arsof-history.org/articles/v3n2_det_404_page_1.html)
  identifies Captain Farquhar in OSS service in Ceylon. His [obituary](https://www.washingtonpost.com/archive/local/1992/07/15/norman-farquhar-dies-at-71/a904dd79-9f18-4933-aa3a-c0f1bdbc7654/)
  reports both Corps of Engineers and OSS service, with no transfer
  dates. The Engineers role remains qualified, not an immediate
  predecessor. Two literal Army cards do not resolve the sequence.
- **Egi V. Fasce:** The [1928 MIT yearbook](https://web.mit.edu/technique/www/scans/1928_Technique.pdf#page=40)
  names the chemist as a research assistant. A [patent filed in
  April 1943](https://patentimages.storage.googleapis.com/e9/0b/65/091a7bbaf254c8/US2384902.pdf#page=2)
  names Standard Oil Development Company as assignee. Neither
  ties the chemist to the OSS filing, proves oil-company employment,
  or establishes work dates relative to OSS. The postwar patent
  assignment does not repair any of those gaps. No Oil Companies
  listing was added.

The saved newspaper pointers for Farr, Farrell and Fars were not
counted as inspected. No original A1-224 personnel dossier was examined.

| Measure | Working SQLite checkpoint |
| --- | ---: |
| Printed rows preserved and linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a documented first inspection | 23,675 / 23,933 |
| First-inspection gaps overall / page 141 / page 142 | 258 / 0 / 29 |
| Profiles with verified employment or self-employment | 776 |
| Profiles with verified affiliation or status | 1,931 |
| Profiles assessed for archival follow-up | 23,692 |
| Citation records / unique source documents | 13,041 / 8,076 |

All **860** Python tests passed. Two imports replayed without
duplicating the 23 attempts or two claims. SQLite, foreign-key,
citation and protected-field checks passed. The [coverage
report](research_coverage.md) lists exact confidence and status totals.
This working checkpoint was not built or deployed to the public site.

The first-inspection queue now consists of pages 142 (29), 143 (44),
145 (46), 147 (46), 148 (45), 149 (45) and 303 (3). The name census
and field comparisons for page 142 have been verified against the
pinned official Army bulk data. With the Batch 1252 checkpoint selected:

```sh
python3 -m scripts.list_source_inspection_gaps --database "$CHECKPOINT" --page 142 --limit 46
```
