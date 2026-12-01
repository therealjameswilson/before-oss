# Batch 1183: page 273 opening checkpoint

This unpublished checkpoint records first reviews for **3 of 46**
page 273 profiles and adds **6 cited claims** (**5 high**, **1 medium**).
**43** page 273 entries still have no first review.

- **Wassily W. Leontief:** the [Harvard faculty minute](https://news.harvard.edu/gazette/story/2002/11/faculty-of-arts-and-sciences-memorial-minute-3/)
  and the [National Bureau of Economic Research’s 1933 report](https://www.nber.org/system/files/chapters/c4295/c4295.pdf#page=14)
  establish his early Harvard appointment and his earlier NBER
  research associateship. The [BLS history](https://www.bls.gov/opub/mlr/2001/06/art3full.pdf#page=3)
  separately dates his federal hiring to 1941. [Bollard](https://kclpure.kcl.ac.uk/ws/portalfiles/portal/128186764/The_Economics_of_the_Second_World_War_Seventy_Five_Years_On_.pdf#page=99)
  places him on leave from Harvard when joining OSS. No sole immediate
  employer or dated federal transfer is asserted. His Kiel research and
  railway ministry assignment in China are separately cited.
- **Rudolph H. Lentz:** an exact Army field match records a post-office
  clerk category at entry in 1943. It establishes no named employer,
  exact work dates, or first OSS day.
- **Edward Leon:** the exact Reserve return for the second of two
  separately printed entries is held. Ten literal Army candidates and
  two uninitialed index entries make a second independent identity
  marker necessary. No occupation or service date was assigned.

The working backup has **23,150/23,933 (96.7284%)** profiles with a recorded
attempt, **726 (3.0335%)** with a verified named employer, **1,757 (7.3413%)**
with a verified affiliation, and **21,947 (91.7018%)** assessed for archival
follow-up. **783** await a first review. All **23,978** original rows remain
linked. SQLite integrity and foreign-key checks passed.

The protected-field reading of page 273 compared four exact fields and
one padded short-number lead; two exact hits were adjudicated, while
the padded lead did not yield a match. The input was pinned to the same
official bulk release and kept private. The original names were checked
in a crop that excludes protected fields.

Use private `research/backups/batch1183-page273-working.sqlite`.
To recreate it on a copy of the [page 272 final database](research_batch_1182_page272_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT army-bulk-match --file PINNED_ARMY_ZIP --source-page 273 --max-candidates 10
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page273-leontief_batch-1183_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page273-army_batch-1183_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1183_page273_army.csv
```

Continue the 43 remaining first reviews. The [OSS operational-group roster](https://ossog.info/personnel.html)
is an identity lead for William Leonardos, not evidence of his earlier
employment. The [NYPL finding aid](https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=84)
lists 1940 Armand Leresche correspondence; retrieve or inspect folder
87:58 before attributing any appointment.
