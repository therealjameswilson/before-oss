# Batch 1200: page 152 Army review (working data)

Reviewed all **12** exact-field leads on
[page 152 of the original index](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=152)
against the rendered original, the pinned **9,200,232**-record Army
corpus, the literal-name census, and the historical codebook.
Three matches supported recorded civilian categories; **nine** were
held, with no occupational category transferred. The only seven-digit
comparison yielded no padded hit.

- Theodore G. Fortier’s October 1941 card records an attendant
  category in recreation or amusement without naming a workplace.
- Frank Forzano’s July 1943 Army card records the meatcutter category
  excluding slaughtering and packing houses. Bertrand R. Foss's
  April 1943 card records the surveyor category. Both are qualified:
  the card date is not the date of the work or of the first OSS duty.
- The Army's Virgi A. and Dionisios forms are not silently substituted
  for Virgil A. Fortney and Dionisius Fotinatos. Walter H. Fortuna’s
  October 20, 1945 candidate comes after OSS dissolution. The Foster
  names and the unconfirmed expansion of W. remain held.

Working coverage: **23,978/23,978** original rows linked;
**23,878/23,933 (99.7702%)** profiles with an attempt,
**747 (3.1212%)** with a verified named employer,
**1,823 (7.6171%)** with a verified affiliation, and
**22,660 (94.6810%)** assessed for archival follow-up.
**55** first reviews remain (**32** on page 152; **23** on page 444).
**984** are in progress, **3,760** need identity review, **258** need
temporal review, and **11,924** require archival review.

Claim grades: **2,113 confirmed**, **6,926 high**, **4,614 medium**,
**535 low**, **514 conflicting**, **5 unresolved**. There are
**12,299** citations and **7,499** unique evidence documents.
SQLite integrity, foreign keys, the protected-field check, and all
**832** Python tests passed. This checkpoint was not
deployed; the [page 151 release](release_batch_1199_page151.md) is live.

Resume from private `research/backups/batch1200-page152-army.sqlite`,
or apply the reviewed evidence and decisions to a copy of the
[page 151 closeout](research_batch_1199_page151_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page152-army_batch-1200_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1200_page152_army.csv
```

Next: verify the primary education and Navy sources for Leslie Truman
Fossel and the French officer sources for André Fourcault, then
continue the remaining page 152 cases. A FOIA request is not a Navy
appointment, and a similarly spelled French officer is not a match.
