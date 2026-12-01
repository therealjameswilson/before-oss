# Batch 1218: page 125 source-inspection closeout

Saved **35** first source inspections. All **46** printed page 125
originals now have an inspection: **24** identity reviews, **16**
archival reviews, **4** occupation or status outcomes, **1** verified
employer outcome, and **1** documented earlier employer outcome. The
batch adds **2** qualified claims. No physical dossiers were inspected.

- **Hazel Dropsey:** a [1930–31 Cincinnati directory](https://apps.cincinnatilibrary.org/citydirectory/WilliamsCincinnatiDirectory_1930-31_Pt01.pdf#page=527)
  records Hazel **M.** Dropsey in retail sales. The OSS index has no
  middle marker or independent locality, so the match remains probable.
  No named employer is stated; addresses are not reproduced.
- **Leon M. Drozdoff:** a [federal employment summary](https://www.govinfo.gov/content/pkg/CPRT-82SPRT26991O/pdf/CPRT-82SPRT26991O.pdf#page=7)
  lists **Leo M.** Drozdoff with both the WPA and OSS. The
  [National Gallery of Art furniture catalog](https://ngabiographies.org/slideshows/iadfurniture)
  credits Leo Drozdoff with a circa-1939 drawing in the
  [WPA's Index of American Design](https://www.nga.gov/stories/articles/creating-index-american-design).
  The earlier project role is qualified because the printed given names
  differ. The artwork dates activity, not hiring or separation.
- **Lawrence E. Droney's** November 1942 Signal Corps course roster is
  not a verified transfer or employment history; the index and roster
  still need an independent identity link and first OSS date.
  **Russell F. Dubes's** Ohio State donor-list mention establishes no
  class date or earlier job. **Madame Dubash** is preserved as printed;
  neither a personal given name nor nationality was inferred.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,967 / 23,933 |
| Profiles with a verified named employer | 758 / 23,933 (3.1672%) |
| Profiles with a verified affiliation or status | 1,856 / 23,933 (7.7550%) |
| Profiles assessed for archival follow-up | 23,027 / 23,933 (96.2144%) |

**966** profiles still need an inspection, including **43** on page 126.
Research dispositions: **557** verified employer, **441** earlier
employer, **3,562** occupation/status only, **362** completed, **1,150**
no reliable result after protocol, **12,011** archival review, **3,984**
identity review, **258** temporal review, **656** conflicting, **2**
blocked by source access, **209** candidate found, **741** in progress,
and **0** not started. Claim counts: **2,113** confirmed, **6,980** high,
**4,662** medium, **535** low, **514** conflicting, and **5** unresolved.
There are **717** possible duplicate groups, **739** conflict flags,
**12,507** citations, **7,650** unique documents, and **37,011**
claim-to-source links.

All **854** Python tests passed. SQLite integrity and foreign-key checks
passed, and the retained checkpoint contains all **35** new attempts.

No new oil-company employment was verified. The working database is
**73** source inspections and **18** cited findings ahead of the
[verified Batch 1215 website](release_batch_1215.md). No new website
build was run for this checkpoint.

Resume from private `research/backups/batch1218-page125-closed.sqlite`
or replay on the Batch 1217 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page125-closeout_batch-1218_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 126 --limit 50
```
