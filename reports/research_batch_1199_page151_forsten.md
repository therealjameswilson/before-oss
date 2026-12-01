# Batch 1199: page 151 Foreign Service checkpoint (working data)

One first review on
[page 151](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=151)
adds two dated, **qualified** civilian employment claims for the
probable match to **Weikko A. Forsten**. **44** first reviews remain
on the page.

- The [October 1940 Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1940-10-october_0.pdf#page=62)
  contemporaneously lists Forsten in Caracas. The
  [1998 career notice](https://afsa.org/sites/default/files/fsj-1998-10-october_0.pdf#page=59)
  dates his Foreign Service clerkship there to 1940.
- In his [firsthand travel account](https://afsa.org/sites/default/files/fsj-1995-09-september_0.pdf#page=29)
  Forsten records departing Caracas on June 21 and arriving in Ankara
  on July 28, 1942. The
  [State Department career notice](https://2001-2009.state.gov/documents/organization/83418.pdf#page=47)
  identifies his Ankara role as code officer. The page image shows
  that the next account, about Basel, is by Janice Plowman.
- The original is ungraded and does not include a usable protected
  field. The later Army Counter Intelligence Corps reference does not
  establish the OSS intake date or direct transfer; the signed
  appointment and independent wartime identifier still need review.
  No Basel affiliation, immediate transfer or last civilian job is
  assigned.

Working database: **23,978 / 23,978** linked originals; **23,933**
active profiles; **23,822 (99.5362%)** with a recorded attempt;
**747 (3.1212%)** verified named employers; **1,819 (7.6004%)**
verified affiliations; **22,604 (94.4470%)** assessed for archival
follow-up. **111** await first review and **984** remain in progress.
Claim grades: **2,113 confirmed**, **6,919 high**, **4,602 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. There are
**12,273** citations and **7,483** distinct source documents.

SQLite integrity, foreign keys, the targeted chronology test and all
**826** Python tests passed. The page 151 findings are not yet public.
Resume from private
`research/backups/batch1199-page151-forsten.sqlite` or replay on a copy
of the [page 150 final database](research_batch_1198_page150_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page151-forsten_batch-1199_2026-12-01.json
```

The pinned Army comparison for page 151 has **18 exact-field** and
**3 padded-only** candidate rows ready for review. None is accepted
by this checkpoint. Review the full exact-field cohort separately,
and never count the padded-only leads as exact matches.
