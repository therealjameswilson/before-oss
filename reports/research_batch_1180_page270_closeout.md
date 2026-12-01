# Batch 1180: page 270 closeout

All **46** profiles on [printed page 270](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=270)
received individual first reviews. The batch adds **10 cited claims**:
**1 confirmed**, **2 high**, and **7 medium**. It supersedes the
[opening checkpoint](research_batch_1180_page270_opening.md).

## Findings and limits

- The [released FBI file](https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2003)
  identifies attorney **Duncan Chaplin Lee’s** last documented civilian
  employer as **Donovan, Leisure, Newton, and Lumbard**. It separates his
  paid work there from a part-time **Russian War Relief** counsel and board
  appointment through the firm. The evidence for a spring 1942
  **Coordinator of Information** appointment is qualified; different
  chronologies do not establish the effective changeover to OSS.
- A [1940 New Jersey National Guard roster](https://www.nj.gov/military/museum/NJ%20National%20Guard%201940.pdf#page=188)
  names **Nelson A. Lecklikner** with Headquarters Battery and Combat Train,
  Second Battalion, 157th Field Artillery. The rare initialized name and
  military context support a qualified match; a signed commission connection
  and any immediate pre-OSS posting remain unverified.
- Six exact Army records support historical civilian categories, including
  **Benjamin Lechner’s** pre-formation clerical category, **Conrad W.
  Lechner’s** statistical clerk or compiler category, and **Kyung S. Lee’s**
  1945 clergy category. No workplace, congregation, or exact last civilian
  job is inferred from them. The dated post-formation entries do not
  establish that the recorded work took place before the person's first
  OSS appointment.
- **Louis A. Lecalvez** and **Louis A. Legalvez** share a printed protected
  field but remain separate original dossiers in Boxes 440 and 443. The
  correct printed **D.** on Jack Lee's row conflicts with the middle
  portion of the Army record; no date, school or employer transfers.
- The [Army history](https://arsof-history.org/articles/v5n1_operation_boston_page_1.html)
  identifies **Derek A. Lee’s** wartime Reserve affiliation but does not
  date it independently before OSS. The **Raymond G. Leddy** and **Jacques
  E. Ledure** leads remain unverified identity matches; no FBI or aviation
  work is attached to those index profiles.

Page dispositions: **1 verified employer**, **6 occupation-only**, **1
conflict**, **29 identity referrals**, **1 temporal referral**, and **8
archival referrals**. No physical personnel file was inspected. All 46
printed names were visually checked in a crop omitting protected fields.

## Coverage

| Measure | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded research attempt | 23,101 (96.5236%) |
| Profiles with a verified named employer | 724 (3.0251%) |
| Profiles with a verified affiliation | 1,752 (7.3204%) |
| Profiles assessed for archival follow-up | 21,861 (91.3425%) |
| Profiles with no recorded first attempt | 832 |
| Profiles with archival-review disposition | 11,782 |
| Citations / distinct evidence documents | 11,840 / 7,165 |

Whole-database claims: **2,107 confirmed**, **6,795 high**, **4,466
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The SQLite integrity and foreign-key checks and the **200-profile**
structural audit passed. The audit does not infer gender from names.

All **744 Python tests** and **78 browser checks**, including **30 axe
checks**, passed. The production build generated **25,854 pages**;
**23,933** direct profiles matched the public shards. All internal links
resolved and **54,294** distinct external URLs were inventoried, not
all fetched. The independent scan found zero unexpected full protected
identifiers in **25,926** public artifacts.

## Resume

Use private `research/backups/batch1180-page270-final.sqlite`. To replay
from the [opening checkpoint](research_batch_1180_page270_opening.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page270-army_batch-1180_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1180_page270_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page270-closeout_batch-1180_2026-11-30.json
```

Continue with page 271. Its earlier discovery attempts do not substitute
for individually adjudicating the outcomes.
