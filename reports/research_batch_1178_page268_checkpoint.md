# Batch 1178: page 268 working checkpoint

**19** profiles received first reviews on
[page 268](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=268).
The batch adds **13** cited claims (**1 confirmed**, **7 high**, **5
medium**) and **2** follow-ups to corroborate already reviewed names.
**26** profiles on the page still await a first review. The public site
remains on the [verified page 267 release](release_batch_1177_page267.md).

- **Clarence John Laughlin** gave his current job as assistant photographer
  at the National Archives in his
  [signed September 1942 fellowship application](https://s3.amazonaws.com/archives.phillipscollection.org/pdf/IRD_1382_a.pdf#page=47).
  The exact Army comparison dates his entry to November 23, 1942.
  The [Montgomery Museum](https://collection.mmfa.org/artist-maker/info?query=Artist_Maker%3D%22200%22&records=60)
  and [LSU](https://guides.lib.lsu.edu/c.php?g=1287357&p=9453215)
  give a distinct military predecessor, the **Signal Corps Photographic
  Center**, and earlier civilian Corps of Engineers and Vogue work.
  No Vogue payroll relationship or exact Army-to-OSS transfer date
  is inferred.
- **Jan Laverge** worked for **American Tobacco Company** before joining
  **Universal Leaf Tobacco Company** in 1934, as documented in
  [Tobacco Merchant](https://files.core.ac.uk/download/pdf/232566012.pdf#page=129).
  The work is earlier than the OSS service identified in the
  [CIA history](https://www.cia.gov/resources/csi/static/dutch-resistance-and-oss.pdf#page=6)
  and a colleague’s oral history. Neither the last pre-service employer
  nor the first OSS assignment date is yet established.
- **Leonard P. Laundergan**'s Reserve card records a general office-clerk
  category, not a named workplace. **David H. Laux** has a combined
  maritime occupation category, not proof of any one of the listed shipboard
  positions. The review rejected **4** materially different Army names
  and kept **5** common-name returns as leads, not public occupations.
  **Edmund J. Lavoie** remains distinct from **Edmund J. Laudie**.

The working database preserves **23,978/23,978** linked index rows and
**23,933** active profiles. Recorded attempts cover **22,984 (96.0348%)**;
**722 (3.0168%)** have verified named employers, **1,746 (7.2954%)** have
verified affiliations, and **21,754 (90.8954%)** have an archival follow-up
assessment. **949** still await a first attempt. **11,765** have an
archival-review disposition. The working database has **11,778** citations
and **7,122** source documents. Claims: **2,106 confirmed**, **6,787
high**, **4,451 medium**, **535 low**, **513 conflicting**, **5 unresolved**.

SQLite integrity and foreign-key checks passed, as did all **725** Python
tests, including three checkpoint regressions.

## Resume

Use `research/backups/batch1178-page268-working.sqlite` in the active
private workspace. To replay from a copy of the page 267 release:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page268-documentary_batch-1178_2026-11-30.json
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 268
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page268-army_batch-1178_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1178_page268_army.csv
```

Continue the remaining **26** first reviews. Barbara Lauwers was
already reviewed before this batch; her existing employer history is
not duplicated. Preserve the printed note and grade layout for the
naval and displaced-field entries rather than assuming a branch from
similar typography.
