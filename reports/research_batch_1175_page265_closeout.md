# Batch 1175: page 265 closeout

All **46** printed entries on [page 265](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=265)
have individual outcomes. **44** received first reviews; Walter C. Langer
and William L. Langer had already been reviewed. This batch adds **13**
cited claims: **6 high** and **7 medium**. The
[working checkpoint](research_batch_1175_page265_checkpoint.md) is superseded.

## Findings and limits

- **Borge O. Langeland** was second mate and radio operator aboard the
  Norwegian merchant ship **M/S Grenanger**. The
  [contemporaneous inquiry](https://krigsseilerregisteret.no/en/forlis/220967)
  was taken in May 1942 and records the ship's April 1942 loss; his
  obituary places it in 1943. The earlier source controls the date.
  The obituary separately records the **99th Infantry Battalion** before
  OSS selection. Neither the paymaster for the merchant job nor the
  immediate military predecessor is asserted. The Air Force Academy
  finding aid links Langeland to OSS and locates his papers in **MS 53,
  Addendum 2, Series Three, Box 20, folders 9–10**.
- **Walter C. Langsam** taught at **Columbia University** and **Union
  College**, according to a [former student’s account](https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1971_08.pdf#page=56)
  and a [1940 campus report](https://www.bard.edu/library/archive/newspapers/students/Bardian/1940/BA40_10_18.pdf#page=2).
  His Columbia doctorate is a separate affiliation. Union employment
  may have overlapped his OSS service; no direct transfer is asserted.
- Among the eight Army-category observations, **Robert P. Lang**
  has a librarian category, **Matthew Langdon** a farm labor category,
  and **Bertrand W. Langer** a student category. No named employer
  or school is inferred. **Robert E. Lang** does not inherit
  Robert P. Lang's occupation.
- The two indexed **Robert A. Lane** spellings, the two **John Lane**
  filings, and the cross-page **Clinton Langhead / Clinton B. Laughead
  Jr.** pair remain separate. **Jettie Mae B. Lankford** is outside
  the bounded literal Army name census; an unrelated negative match
  was not claimed.

Page dispositions: **2 verified employer**, **1 documented earlier
employer**, **1 completed**, **8 occupation-only**, **6 conflicts**,
**25 identity referrals**, and **3 archival referrals**. No paper
personnel folders were inspected in this batch.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a recorded attempt | 22,874 (95.5751%) |
| Profiles with a verified named employer | 720 (3.0084%) |
| Profiles with a verified affiliation | 1,735 (7.2494%) |
| Profiles assessed for archival follow-up | 21,655 (90.4818%) |
| Profiles without a recorded attempt | 1,059 |
| Profiles with archival-review disposition | 11,752 |
| Citations / unique documents | 11,698 / 7,060 |

Whole-database claims: **2,105 confirmed**, **6,770 high**, **4,420 medium**,
**535 low**, **513 conflicting** and **5 unresolved**. See the
[coverage report](research_coverage.md) for all dispositions.

## Resume

Use the independently SQLite-validated private backup
`research/backups/batch1175-page265-final.sqlite` in the active private
workspace. To replay this closeout on a copy of the
[Army-reviewed checkpoint](research_batch_1175_page265_checkpoint.md#resume):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page265-closeout_batch-1175_2026-11-30.json
```

Continue the complete-index queue with page 266. The profiles that need
a first attempt are separate from records with open identity, chronology,
or physical-folder questions.
