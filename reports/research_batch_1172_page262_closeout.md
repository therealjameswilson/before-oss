# Batch 1172: page 262 closeout

All **46** original records on [page 262](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=262)
have individually recorded first reviews. There are **22** new cited claims
since the page 261 release: **13 high** and **9 medium**.

## Findings and limits

- **Weston La Barre** taught at **Rutgers** and then worked as a community
  analyst for the **War Relocation Authority**. The
  [Topaz closing report](https://digicoll.lib.berkeley.edu/nanna/record/176837/files/brk00003362_7a.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=1)
  dates his WRA appointment to May 12, 1943, and departure on military
  furlough to June 26. It does not establish an immediate transfer from
  WRA to OSS. The [Smithsonian finding aid](https://sirismm.si.edu/EADpdfs/NAA.1976-057.pdf#page=4)
  distinguishes the earlier Rutgers appointment, a research fellowship and
  university study.
- **Valerian Lada-Mocarski** was listed as an assistant treasurer at
  **J. Henry Schroder Banking Corporation** in the
  [January 1927 bankers directory](https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/january-1927-598441/content/fulltext/rmbd_192701_06_newyork).
  The [Somary archive](https://archives.jean-monnet.ch/doc/inventaires/pdf/FelixSomary.pdf#page=51)
  separately ties him to the bank in 1932. The two records do not establish
  continuous tenure or his final civilian appointment.
- **Persis Ladd** graduated from **Radcliffe College** in 1944 and then
  joined OSS, according to her [Harvard Crimson interview](https://www.thecrimson.com/article/1994/6/7/away-from-college-vets-get-education/).
  A separate obituary agrees on the degree year and wartime service.
  Radcliffe is recorded as student status, not employment.
- **Clifford G. Kyllo** has a matching dated Army entry in the
  [North Dakota service compilation](https://www.veterans.nd.gov/sites/www/files/documents/resource/K.pdf#page=95).
  For **Vangjel N. Kyrias**, a
  [contemporary roster](https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=19)
  corroborates wartime OSS identity but gives no earlier posting. Both
  comparisons were performed privately and no full number is retained
  in the public data or reproduced here.
- **Håkon Kyllingmark** has a distinct Norwegian military and earlier
  commercial history. An OSS-funded Allied assignment is not proof he
  became a U.S. employee. The two **Lacabanne/Ladabanne** filings remain
  separate. Earlier work associated with **William Laas** and **William
  Sterling Byrd Lacy** remains qualified because the evidence does not
  establish the OSS identity link.

Page dispositions: **2** completed, **2** documented earlier employer,
**8** occupation-only, **5** conflicts, **18** identity referrals and
**11** archival referrals. A referral does not establish that the paper
file was inspected or that no employer existed.

## Coverage

| Measure | Count |
| --- | ---: |
| Linked original index rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a recorded attempt | 22,741 (95.0194%) |
| Profiles with a verified named employer | 718 (3.0000%) |
| Profiles with a verified affiliation | 1,720 (7.1867%) |
| Profiles assessed for archival follow-up | 21,535 (89.9804%) |
| Profiles without a recorded attempt | 1,192 |
| Profiles requiring archival review | 11,729 |
| Citations / unique documents | 11,605 / 6,982 |

Whole-database claims: **2,105 confirmed**, **6,746 high**, **4,394 medium**,
**535 low**, **513 conflicting** and **5 unresolved**. See the
[coverage report](research_coverage.md) for full disposition counts.

## Resume

Use `research/backups/batch1172-page262-closed.sqlite` in the active private
workspace. To replay from a copy of the
[previous checkpoint](research_batch_1172_page262_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page262-closeout_batch-1172_2026-11-30.json
```

Continue with the first reviews of page 263; preserve printed variants and
compare independently dated pre-OSS roles.
