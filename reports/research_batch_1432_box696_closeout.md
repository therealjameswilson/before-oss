# Batch 1432: Box 696 documentary review

Visually checked all **31** filings on [p. 419, rows 26–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=419) and [p. 420, rows 1–10](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=420). The first is Mary Semack and the last Edna D Serlick, all at `230/86/40/04`. The printed `CAMDR` remains unchanged. The `FR. AIR` note belongs to André Sérot in Box 697, not Box 696.

## Documentary decisions

- **Mario V. Semolich.** The matching Army card dates intake to **May 21, 1943**; [the OSS board interview, entry CXVII, printed pp. 26–27](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=26) says **May 23, 1943**. Preserve the discrepancy. It may reflect different administrative events, but the available records do not prove that. The interview identifies the **Palmer House** in Chicago as his civilian workplace and the Army card independently agrees with a broad cooks category. The company remains his last documented civilian employer, not his immediate OSS predecessor. Do not assign a last payroll date from either Army date.
- **Amos E. Sentman.** [The OSS board interview, entry CII](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=64), retains his **November 27, 1917** Regular Army entry and **September 1942** assignment to OSS. The January 1939 same-name Army lead has a different field. Neither it nor a neighboring interview establishes a particular predecessor unit or civilian employer for Sentman.
- **Toshiye A. Sera and Mary Semack.** The [June 1943 student directory, printed p. 28](https://digicoll.lib.berkeley.edu/record/176281/files/cubanc_35_1_00263103ta.pdf#page=31) places Sera at Boulder and the [School of Pharmacy alumni roll, printed p. 7](https://digitalcollections.cuanschutz.edu/downloads/b9bes-asm49/CUHSLSSP_M448.pdf#page=7) names her and gives a **1943** graduation year. Her matching printed-prefix card dates **June 8, 1944** Women's Army Corps entry and classifies pharmacists, but names no workplace. Semack's card instead dates **March 11, 1943** Auxiliary Corps entry. The contemporary codebook's **Maids, general** label corrects the opening note's hotel-clerk interpretation. Both affiliations are distinct from OSS entry. The older Auxiliary matcher remains unchanged; the later WAC card was verified separately by unique printed-field agreement, full name, the post-conversion date, private grade and branch marker.
- **Boris Sergievsky.** The [November 1940 contemporary interview](https://www.newyorker.com/magazine/1940/11/09/sergievsky) places his early paid labor at the Holland Tunnel but does not name the contractor. The [Sikorsky archive](https://sikorskyarchives.com/wp-content/uploads/archives-newsletters/NEWS-2000-06.pdf#page=4) dates his test work in 1934, and the Smithsonian corroborates it in 1937. The [August 1940 article](https://www.newyorker.com/magazine/1940/08/10/the-winged-s-i) identifies the separate **Helicopter Corporation of America** vice-presidency. The November interview also documents test flying and ownership there. Sources disagree on the early Sikorsky sequence and do not establish the final civilian employer or military-to-OSS effective date.
- **Renzo Sereno.** The [professional-journal memorial, printed p. 487](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/850CE565AD20916EEE1AF3A449024752/S0003055400283214a.pdf/div-class-title-the-rev-arthur-a-north-s-j-div.pdf#page=1) corroborates earlier University of Rome education and Chicago research. [Historical scholarship, note 25](https://www.altreitalie.it/kdocs/78692/17.pdf#page=16) points to his September 26, 1942 OWI letter. The additional education and OWI results stay qualified because the evidence does not independently link the OSS appointment or prove its immediate predecessor.
- **Other cards and identifications.** The reported earlier Greek Army service of Hercules J. Sembrakis is qualified, without a date or unit. Royal F. Sengstacken Jr.'s Reserve entry is not an active-duty date, and the older physician's career does not belong to him. Frank J. Senfft and William G. Seremetis remain documented variants, not silent corrections. Unverified occupational values for Lester L. Seng, Walter Sereda and Edwin P. Serian were not mapped to named work. No dates or jobs were transferred to Alexander Serigos from unrelated matches.

## Coverage and validation

The numeric comparison returned **11** name agreements, **2** nonshared spelling differences with previous reviewed identity explanations and **1** miss. Two additional prefixed cards were verified separately. The batch adds **31** documented research attempts and **31** new affiliations and claims (**17** high, **14** medium), revises **5** affiliations and **6** claims in place, and adds **38** citations. No earlier claim, affiliation, raw printed field or filing membership was lost. Two link statuses and 18 evidence annotations were updated. Both imports were idempotent; SQLite integrity, foreign keys and the automated 200-profile check passed.

Box dispositions: **11** temporal reviews, **8** primary archival reviews, **5** identity reviews, **3** occupation-only, **2** documented-prewar-employer, **1** verified-employer and **1** completed. This is not a count of newly verified employers.

The checkpoint retains **23,978** linked source rows and **23,930** active profiles. It contains **44,998** reviewed attempts, **16,827** citations and **9,705** distinct documents. Index linkage, logged research attempts, first inspection and archival assessment remain at **100%**; completed research protocols do not. Verified named employer: **822** profiles (**3.4350%**). Verified affiliations: **2,233** (**9.3314%**). Primary archival review: **11,306**. See [status and confidence counts](research_coverage.md).

The staged Pages-compatible build contains **26,285** HTML files: **26,284** directory-index routes plus 404. No prior routes were lost. All **23,930** direct profiles match the **26** shards and **11** redirects. All internal links resolve, with **55,843** unique external links inventoried (not all fetched). All **67** manifest assets matched (**204,791,946** bytes); the privacy audit found no unexpected service-number matches in **26,357** artifacts. Staged manifest SHA-256:

`e3a61e1696e46dc02e42a1f1ea16b985f38b95375095078073da5ad7acc7a84c`.

All **1,545** Python tests and static type checks passed. **87** browser checks passed on desktop, phone and tablet: **33** core, **6** analysis, **30** axe, **9** Box 695 regressions and **9** Box 696 checks.

The [Batch 1431 release](release_batch_1431.md) remains live and was rechecked independently. Its hosted Test and Pages runs passed. This Box 696 snapshot is staged, not deployed.

Replay on a private copy of Batch 1431:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box696-closeout_batch-1432_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 697](../research/box697-opening_2026-12-06.md), **29** filings.
