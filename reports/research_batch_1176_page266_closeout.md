# Batch 1176: page 266 closeout

All **46** original entries on [page 266](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=266)
received individual first reviews. This batch adds **21** cited claims
(**7 high**, **14 medium**). These are research outcomes, not a declaration
that the archival folders have been examined.

## What the records establish

- **Jack V. Lanterman** recalls receiving his new orders while at
  **Fort Meade** before reporting to OSS in Washington. In the same
  [oral history](https://collections.digitalmaryland.org/digital/api/collection/saac/id/45724/download#page=18)
  he recounts earlier coast-artillery training and an Army Reserve
  commission. The [1946 Senate record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1946-pt6/pdf/GPO-CRECB-1946-pt6-12-1.pdf#page=101)
  corroborates the name and branch, not the transfer date. The immediate
  assignment is military; no civilian employer was identified.
- **Vincent J. Laperuto** matches the name and grade in a
  [May 1944 board report](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=32),
  but one position of the indexed service field disagrees with available
  report text. The source’s shoemaking and Army training details therefore
  remain a candidate record, not facts attached to the public profile.
- **Harold P. Larson** matches the name, grade and protected numeric
  field in [May 1945 OSS orders](https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10121.pdf#page=7).
  The orders confirm identity and wartime Army branch, not when he joined
  the Infantry. **Jerry Lapid** has independently cited wartime mentions,
  but neither establishes service or a job before OSS.
- Nebraska's [1934–35 education directory](https://govdocs.nebraska.gov/epubs/E2200/D001-193435.pdf#page=38)
  documents **Durfee Larson** as a high-school principal. The link to
  the indexed lieutenant remains qualified, as does the Danish War
  Ministry entry for the **Flemming B. Larsen** candidate. The **Frances
  F. Lanza** candidate's study at Bryn Mawr is separate from reported
  wartime Department of Justice work of unestablished sequence.
- The two **Evelyn Larsen** filings and the cross-page **William F.
  Larsen / William F. Larson** pair remain separate. **Raymond
  Lapalme**'s combined filling-station/parking-lot category names no
  oil-company employer. **George Lara**'s matching 1946 Army card
  contributes no earlier job.

Page dispositions: **1 completed**, **15 occupation-only**, **4
conflicts**, **19 identity referrals**, and **7 archival referrals**.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a recorded attempt | 22,920 (95.7674%) |
| Profiles with a verified named employer | 720 (3.0084%) |
| Profiles with a verified affiliation | 1,741 (7.2745%) |
| Profiles assessed for archival follow-up | 21,698 (90.6614%) |
| Profiles without a recorded attempt | 1,013 |
| Profiles with archival-review disposition | 11,759 |
| Citations / unique documents | 11,724 / 7,079 |

Whole-database claims: **2,105 confirmed**, **6,777 high**, **4,434
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The 200-profile automated audit passed its seven structural checks. It
cannot check a gender stratum because the index has no gender field and
the project does not infer it from names.

## Resume

Use `research/backups/batch1176-page266-final.sqlite` in the active
private workspace. To replay on a clone of the
[working checkpoint](research_batch_1176_page266_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page266-closeout_batch-1176_2026-11-30.json
```

Continue with page 267. A recorded attempt is distinct from the archival
or corroboration work still needed on profiles already reviewed.
