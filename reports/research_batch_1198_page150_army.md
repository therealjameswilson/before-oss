# Batch 1198: page 150 Army checkpoint (working data)

The eight exact Army candidates on [page 150](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=150)
received reviewed decisions: **4 accepted**, **4 held**, **0 rejected**.
The original name columns were checked from the facsimile. These
are eight first reviews, with **35** on this page still awaiting one.

- Salvatore Folsoi, Ralph H. Fong, Costanzo Forcione and Merton A.
  Ford have separately cited **medium-confidence** civilian
  categories: retail manager, machinist’s apprentice, general-office
  clerk, and manager or official not elsewhere classified. The cards
  name no employers and do not date the jobs or their relation to
  the first OSS assignment.
- The original records print Ferard F.X. Foley and a discordant Army
  transcription. The nonshared field makes this a useful lead, but
  neither spelling is corrected and no category or date transfers.
  The physical Army image and the signed OSS application are the
  appropriate checks.
- Peter F. Foley, Jack Forbes and Frank J. Ford have similarly
  initialized or exact-name alternatives. A dated locality, prior
  work record or signed first posting is needed to support an
  earlier occupation. None is transferred from the comparison alone.

Working numbers: **23,978** original rows linked; **23,933** active
profiles; **23,786** with recorded attempts (**99.3858%**); **747**
verified named employers (**3.1212%**) and **1,818** verified
affiliations (**7.5962%**); **22,570** archival assessments
(**94.3049%**). **147** await first review, **984** remain in
progress, **11,904** require archival review, and **730** profile
conflict flags are recorded. There are **12,247** citations and
**7,460** distinct evidence documents. Claim grades: **2,113
confirmed**, **6,918 high**, **4,597 medium**, **535 low**, **514
conflicting**, **5 unresolved**.

SQLite integrity, foreign keys and the targeted batch test passed.
This research update has not been published. Resume from private
`research/backups/batch1198-page150-army.sqlite` or replay on a copy
of the [page 287 final checkpoint](research_batch_1197_page287_closeout.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page150-army_batch-1198_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1198_page150_army.csv
```
