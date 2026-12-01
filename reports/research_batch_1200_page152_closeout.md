# Batch 1200: page 152 first-review closeout

All **46** [printed originals](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=152)
remain distinct with a recorded first review. This batch adds **44**
first reviews and **8** cited claims (**4 high**, **4 qualified medium**).
Two previously researched profiles were retained. No physical file
was examined, and first reviews are not completed pre-histories.

- The [Manchester Evening Herald, December 24, 1946, p. 11](https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1946-12-24.pdf#page=6)
  places **Leslie Truman Fossel** on Elmo Roper’s staff in New York
  before Navy entry in 1941. It directly links Fossel's wartime Navy
  and OSS service; a [dated 1944 OSS staff table](https://czasopisma.ipn.gov.pl/index.php/arpl/article/download/2648/2612/3803#page=7)
  independently lists Lieutenant Leslie Fossel. The named employer is
  the staff of Elmo Roper, not the later Roper Center, Fortune, or a
  specific corporate entity. The earlier South Dakota newspaperman
  description provides neither a newspaper nor employment dates.
- The [Musée de la Résistance account](https://www.museedelaresistanceenligne.org/media.php?expo=&media=9388)
  identifies **Roger Fosset** with BCRA in England before a July 1944
  OSS deployment. This does not prove a permanent or immediate
  handoff. The French defense inventory supplies a dossier locator
  for the chronology and for a reported birth-year discrepancy.
- **William C. Fowle’s** [oral history](https://salisburyassociation.org/fowle-william/)
  dates the probable candidate’s work at Hotchkiss and Williams.
  The [wartime Dartmouth notice](https://archive.dartmouthalumnimagazine.com/article/1945/2/1/1908)
  gives the initialized name and Navy grade, but no date linking him
  to OSS. The earlier appointments are qualified and excluded from
  verified-employer analytics.
- The [Army checkpoint](research_batch_1200_page152_army.md) keeps
  nine candidates on hold and records three occupation categories
  without inferring employers. Fred W. Foster’s explicit **USNR**
  note distinguishes his branch from the Army default.
- Camille Fort’s wartime network is documented without a reliably
  dated earlier occupation. André Fourcault is not equated with
  Pierre Fourcaud. The Marion L. Fostner typist entry and the variant
  Gassey Fontenot/Foutenot are retained as leads; no role or merger
  was inferred.

Page outcomes: **32** need identity review, **9** require archival
review, **4** are occupation-only, and **1** has a documented earlier
employer.

| Coverage measure | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,910 / 23,933 (99.9039%) |
| Verified named employer | 748 / 23,933 (3.1254%) |
| Verified affiliation | 1,825 / 23,933 (7.6255%) |
| Assessed for archival follow-up | 22,690 / 23,933 (94.8063%) |

Queue: **23** not started; **984** in progress; **282** candidate
found; **3,783** need identity review; **258** need temporal review;
**551** verified employer found; **437** documented earlier employer;
**3,516** occupation only; **647** conflicting sources; **1,156** no
reliable result after protocol; **2** blocked by source access;
**11,932** require archival review; **362** marked completed.
There are **717** possible duplicate groups and **730** conflict flags.

Claim grades: **2,113 confirmed**, **6,929 high**, **4,616 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. There are
**12,326** citations and **7,524** unique evidence documents.
SQLite integrity, foreign keys, the page-level protected-field scan
and all **834** Python tests passed.
These are working totals; this checkpoint did not redeploy the
[verified page 151 release](release_batch_1199_page151.md).

## Resume

Use private `research/backups/batch1200-page152-final.sqlite` or
import both bundles on a copy of the
[page 152 Army checkpoint](research_batch_1200_page152_army.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page152-documentary_batch-1200_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page152-closeout_batch-1200_2026-12-01.json
```

All **23** remaining first reviews at this checkpoint are on page
444, rows 24–46. Review the matched Army fields separately from
documentary leads, including George Reginald Starr’s mining-
equipment work. The large follow-up queue is not resolved by
finishing the first pass.
