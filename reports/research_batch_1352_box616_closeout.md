# Batch 1352: Box 616 documentary review

**December 5, 2026.** Reviewed all **17** filings at location
230/86/38/06: [printed p. 375, rows 38–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=375)
and [printed p. 376, rows 1–8](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=376).
Redacted page renders verified the box boundaries and the abbreviated
notes `Extract fr`, `Also Van`, `One fold`, and `Also 347`. No original
Box 616 personnel jacket was opened.

- **Nelson P. Poynter.** The [official inter-American agency history](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523/html/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523.htm)
  places him in its Press Section during 1941. National Archives
  memoranda from [December 1941](https://text-message.blogs.archives.gov/2018/08/07/the-importance-of-australia-1941/)
  and [January 1942](https://text-message.blogs.archives.gov/2018/07/12/british-opinion-about-the-united-states-after-pearl-harbor/)
  document his subsequent Foreign Information Service work. Those
  functions passed to the Office of War Information, not to OSS.
  The organizational history does not settle Poynter's personal
  transfer, so the previous immediate pre-OSS flag is removed. The
  *St. Petersburg Times* editorship remains the best-supported last
  civilian employer before government service. The
  [Indiana Journalism Hall of Fame](https://www.ijhf.org/members/1976/nelson-poynter)
  identifies five earlier newspapers and the 1938 general manager
  role, stored as qualified claims. The [Library of Congress](https://www.loc.gov/item/sn85042556/)
  establishes *The Columbus Citizen* as the period title; the Hall's
  spelling is retained as found. [Indiana University](https://honorsandawards.iu.edu/awards/honoree/714.html)
  dates his B.A. to 1924, rather than the Hall's 1925, and confirms his
  1927 Yale degree. Neither degree is a claim of university employment.
- **Eugene Barnum Power.** The [Clements Library](https://clements.umich.edu/timeline/march-1940-clements-acquires-microfilms-of-18th-century-magazines/)
  documents the 1938 founding under the period company name
  *University Microfilms, Inc.* That remains a qualified last civilian
  affiliation, not a dated transfer. The [University of Michigan](https://michiganross.umich.edu/news/celebrating-century-exceptional-michigan-ross-graduates)
  documents his 1927 and 1930 degrees separately from his work.
- **Armand R. Poyant.** Fairhaven's [school alumni list](https://millicentlibrary.org/sites/millicentlibrary.org/files/attachments/AboutOurHighSchool-1954.pdf#page=30)
  records the class of 1942; the named affiliation is student attendance,
  not earlier work at the school or the later job the alumni list mentions.
- **Army evidence.** Exact protected-field matches date Justin J.
  Powers's enlistment to **June 24, 1942**, Richard W. Powers's to
  **September 15, 1942**, and Armand R. Poyant's to **April 13, 1943**.
  All three postdate the establishment of OSS and are qualified
  pending dated personal assignments. Codebook images 171 and 174
  verify the civilian categories (metalworking, photography, and
  stenography/typing, respectively) without identifying employers.
  John L. Power's padded comparison points to a post-dissolution
  card and adds no facts. Walter E. Powers's middle-initial/suffix
  discrepancy stays unresolved; the first lieutenant's filing is separate.

Added **17** cited claims (**5 high**, **12 qualified medium**) and
revised **3** existing claims in place. The bundle contains **48**
claim-to-source links and adds **22** distinct citations to coverage.
Batch dispositions: **11** archival reviews, **3** temporal reviews,
**1** documented earlier employer, **1** verified employer retained,
and **1** retained conflict. One profile gained a verified affiliation;
none gained a verified employer. The database contains **15,066**
citations to **8,847** distinct documents.

All **23,978** source rows map to **23,932** active profiles with
documented source inspections and archival assessments. **801 (3.3470%)**
have verified employment or self-employment; **2,077 (8.6788%)** have a
verified affiliation; **12,148** remain in requires-archival-review
status. Source inspection coverage does not mean every history is complete.

SQLite integrity, foreign keys, repeat import, frozen index fields,
unchanged row-to-person mappings, targeted public projections and all
seven checks in the [200-profile audit](profile_audit.md) passed.
**1,205** Python tests passed in the checkout; the private-database test
passed separately. The 11 changed files passed the protected-reference
scan. The [public snapshot](release_batch_1341.md) was not rebuilt
or redeployed.

Resume from the private `batch1352-box616-recheck.sqlite` checkpoint.
To reproduce the checkpoint, import into a private copy of the Box 615 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box616-closeout_batch-1352_2026-12-05.json
```

Next: **Box 617**, **23** filings at printed p. 376, rows 9–31.
