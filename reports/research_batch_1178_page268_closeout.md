# Batch 1178: page 268 closeout

All **46** profiles on [page 268](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=268)
have individual outcomes. **45** received their first review; Barbara
Lauwers had previously been reviewed. The batch adds **14** cited
claims: **1 confirmed**, **7 high**, **6 medium**. The
[intermediate checkpoint](research_batch_1178_page268_checkpoint.md)
is superseded.

## Findings and limits

- **Clarence John Laughlin** records his job as **assistant photographer
  at the National Archives** in his
  [signed September 1942 application](https://s3.amazonaws.com/archives.phillipscollection.org/pdf/IRD_1382_a.pdf#page=47).
  The exact Army record dates his entry to November 23, 1942. The
  **Signal Corps Photographic Center** is the best-supported immediate
  military predecessor, not his civilian employer. Earlier Army
  Corps of Engineers photography was civilian work; a **Vogue**
  assignment does not prove a staff contract.
- **Jan Laverge** worked for **American Tobacco Company** before
  joining **Universal Leaf Tobacco Company** in 1934, according to
  [Tobacco Merchant](https://files.core.ac.uk/download/pdf/232566012.pdf#page=129).
  These are earlier employers, not established final employment or
  a direct transfer to OSS.
- A New York State Military Museum record dates **Victor Lavinskas’s**
  candidate history with **Company G, 165th Infantry**. The abbreviated
  later OSS roster does not fully reconcile the officer and enlisted
  fields, so the association is qualified. The Army medical history
  names **Fay H. Lawler** as an interpreter; its connection and sequence
  relative to the indexed civilian appointment remain unverified.
- The near-name **Lawrence**, **Lawson**, and **Edmund Laudie / Edmund
  Lavoie** groups remain visible as separate dossiers. The bounded
  comparison for **Annie S. Lawson** did not corroborate the printed
  prefix, and is not evidence for a named employer.

Page dispositions: **2 verified employer**, **1 documented earlier
employer**, **7 occupation-only**, **4 conflicts**, **27 identity
referrals**, and **5 archival referrals**. No physical personnel folder
was inspected in this batch.

## Privacy correction

One original rank cell contains a formatted number-like value with no
normalized serial. The previous export did not mask that layout; the
extended audit found **5** occurrences in the prior production build.
The new build masks the value wherever it appears in generated pages or
data, includes the formatted and digits-only forms in the independent
audit, and leaves all private source cells unchanged. This correction
does not rewrite earlier Git history or purge old copies.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active profiles | 23,933 |
| Profiles with a recorded research attempt | 23,010 (96.1434%) |
| Profiles with a verified named employer | 722 (3.0168%) |
| Profiles with a verified affiliation | 1,746 (7.2954%) |
| Profiles assessed for archival follow-up | 21,777 (90.9915%) |
| Profiles without a first attempt | 923 |
| Profiles with archival-review disposition | 11,769 |
| Citations / unique documents | 11,792 / 7,132 |

Whole-database claims: **2,106 confirmed**, **6,787 high**, **4,452
medium**, **535 low**, **513 conflicting**, and **5 unresolved**.
The 200-profile automated audit passed its seven structural checks.
It does not infer a gender stratum the index does not provide.

## Resume

Use `research/backups/batch1178-page268-final.sqlite` from the active
private workspace. To replay this closeout on a copy of the
[working checkpoint](research_batch_1178_page268_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page268-closeout_batch-1178_2026-11-30.json
```

Continue the complete-index queue with page 269. Recorded attempts,
verified employers, and unresolved archival questions are different measures.
