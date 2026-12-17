# Batch 1643: Employer follow-up and provenance corrections

This batch records **22** outcomes from the 60-profile follow-up queue.
It adds **ten** cited claim versions: **eight high** and **two qualified
medium**. Six older placements are retained in the review history rather
than duplicated on their profiles. **Six** people newly meet the
verified-employer or self-employment threshold. No source rows or people
were merged, and no new original personnel files were examined.

- **Martin B. Chittick:** A [1938 federal court opinion](https://law.justia.com/cases/federal/appellate-courts/F2/95/22/1563008/)
  explicitly identifies Chittick as a **Pure Oil employee in May 1934**.
  The separate [patent bibliographic record](https://patents.google.com/patent/US1814292A/en)
  supplies his full name and company, and an [ASTM byline](https://store.astm.org/stp47839s.html)
  records his 1940 company affiliation. The employee finding rests on
  the court's statement, not the patent assignment. The profile and
  [Oil Companies category](https://therealjameswilson.github.io/before-oss/oil-companies/)
  show earlier employment, with no unsupported job title or claim of
  continuous employment through recruitment.
- **Lester Armour:** The Field Museum's [February 1971 memorial](https://archive.org/details/bulletin42fiel/page/n40/mode/2up)
  identifies his position as executive vice president of the packing
  business; a [trade journal](https://fraser.stlouisfed.org/files/docs/publications/nfr/mcbanker/midcontinentbanker_196306.pdf#page=48)
  names Armour & Co. and dates entry to 1918. The museum, banking notice
  and [contemporary Time report](https://time.com/archive/6746530/business-finance-chicago-changes/)
  give different reported departures. The job is verified; the end date
  is left open. Neither a later directorship nor a trusteeship is newly
  counted as civilian employment.
- **James Russell Forgan:** A [1937 business report](https://time.com/archive/6761678/business-finance-forgan-for-field/)
  distinguishes his earlier Chicago bank vice presidency, the 1931 move
  to Field, Glore & Co., and the 1937 renaming to Glore, Forgan & Co. His
  [OSS colleague's account](https://www.cia.gov/resources/csi/static/At-Work-with-Donovan.pdf#page=3)
  corroborates the wartime identity, not an exact date of leave from the firm.
- **Norman Newhouse:** The [Washington Post](https://www.washingtonpost.com/archive/local/1988/11/08/media-exec-n-newhouse-dies-at-82/bb6e9bc6-7377-4cdb-8df7-c01184da49a8/)
  and [Los Angeles Times](https://www.latimes.com/archives/la-xpm-1988-11-07-mn-4-story.html)
  distinguish the Staten Island Advance work from the Long Island Press
  editorship. The former was not inferred from family ownership.
- **Philip Hall Coombs and Corey Ford:** The [Foreign Service Journal](https://afsa.org/sites/default/files/flipping_book/0506/files/assets/common/downloads/The%20Foreign%20Service%20Journal%2C%20May%202006.pdf#page=64)
  corroborates Coombs's economics instructorship at Williams College.
  Dartmouth's [archival biography](https://archives-manuscripts.dartmouth.edu/agents/people/1230)
  and [Rauner account](https://raunerlibrary.blogspot.com/2014_03_02_archive.html?m=0)
  establish Ford's early freelance writing. Neither magazine named
  in the sources has been recategorized as his staff employer.
- **Two corrections:** Colby Cogswell's First Boston work is retained
  as a qualified lead, without an inferred continuous 1939–June 1943
  span. The [1944 Army listing](https://archive.dartmouthalumnimagazine.com/article/1944/3/1/dartmouth-war-directory)
  does not date the bank appointment. Carl Marquard's Mascot Pictures
  account remains qualified; a citation about the separate photographer
  Irene Marquardt was removed from the public claim and preserved in
  the prior review history.

| Coverage measure | Batch 1643 |
| --- | ---: |
| Printed index rows linked | 23,978 of 23,978 |
| Active profiles with a documented attempt and source inspection | 23,929 of 23,929 |
| Logged research attempts | 50,293 |
| People with a verified employer or self-employment | 950 (3.9701%) |
| People with a verified affiliation | 2,546 (10.6398%) |
| Profiles primarily requiring archival review | 9,458 |
| Profiles with original personnel-file material examined | 9 |
| Citation records / distinct source documents | 21,906 / 12,398 |

See the [coverage report](research_coverage.md) for confidence, duplicate
and research-status counts. The open private cohort includes **38**
profiles: **19** military or other anchors, **14** government or
professional anchors, and **five** qualified named leads. These are not
the only unresolved profiles in the complete index.

### Provenance and checks

- Field Museum Bulletin, printed p. 15 (PDF image 41), SHA-256
  `042da99a155cc479c8dcb0248a1744fcb3ff84d794ce729bce4e80d5404cc9fb`.
  Mid-Continent Banker, printed p. 48 (image 48),
  `12c0b04e18149918285e8677a17b931f34787bce479e5748150dd1ebb94c57cf`.
- Foreign Service Journal, printed p. 62 (image 64),
  `fedb1e0049d7d39daf092aa2394b4df0684e9a12d9877765e7540090e9e097c9`.
  At Work With Donovan, printed p. 73 (image 3),
  `4b1f20647e815329b93ec663524d991400ff8645ca956ab691ad6ccebfff6c67`.
  The PDF pages were visually inspected and hashes checked during replay.
- Two independent SQLite replays checked integrity, foreign keys, repeat
  imports, preservation of original index rows and person links, and
  unchanged file-status flags and outside-cohort data.
- The [200-profile audit](profile_audit.md) passed seven checks. The Python
  suite ran 1,887 tests with one skip and no failures.
- The static build produced 26,609 HTML pages. All internal links resolved;
  65,577 distinct external URLs were inventoried, not all checked live.
  All 81 release browser checks, including 30 axe checks across desktop,
  phone and tablet, passed. The public identifier scan found no unexpected
  full-identifier matches in 26,681 artifacts.
- The local public manifest verified all 67 assets (226,103,611 bytes),
  SHA-256 `6db6b09666c21e23b82845c77192a8cacd72252a1e85f8746a662cfb87a5e99b`.
