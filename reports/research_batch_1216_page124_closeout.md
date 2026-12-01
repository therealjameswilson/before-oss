# Batch 1216: page 124 source-inspection closeout

Saved source inspections and individualized follow-up for the remaining
**29** page 124 profiles. The **46** originals on the page now have
recorded inspections: **26** identity reviews, **9** archival reviews,
**6** occupation or affiliation-only outcomes, **3** verified employer
outcomes, and **2** separately preserved conflicts. The new evidence
adds **5** high-confidence claims; no physical dossier was inspected.

- **Russell Shinnick Dozer:** Jesse H. Shera's [firsthand professional
  account](https://distantreader.org/stacks/carrels-old/college-and-research-libraries/cache/crl-11058.pdf#page=10)
  identifies the Library of Congress's Legislative Reference Service
  as earlier employment and dates the Coordinator of Information
  appointment to 1941. An [original OSS memorandum](https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/NARA-Nov-2017/104-10172-10189.pdf#page=127)
  independently links him to the Division of Special Information. A
  later professional obituary dates his Library of Congress period
  through 1942; the exact separation, change of assignment, or overlap
  is not established. His [1931 Ohio State thesis](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1728488732342968&disposition=inline#page=1)
  documents schooling separately, not employment.
- **René Drap:** the [Hérault archives account](https://www.france-libre.net/site/wp-content/uploads/2017/12/livret_cnrd_2018_web_0.pdf#page=16)
  places his Free French enlistment in 1941 and describes subsequent
  signals service. His indexed grade agrees with the municipal account,
  and the [French military archive inventory](https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=233)
  supplies his personnel-file reference for follow-up. The departmental and
  municipal accounts differ on a later mission date, which is not
  assigned as his first OSS duty. No civilian employer is named.
- **Madeline A. Drendel:** the [Daily Herald obituary](https://www.legacy.com/us/obituaries/dailyherald/name/madeline-drendel-obituary?id=30119587)
  identifies her as an OSS secretary and a 1936 Naperville High School
  graduate. It also names Continental Bank & Trust Company but does not
  date or sequence her employment there. The bank is an archival lead,
  not a verified pre-OSS job.
- The newspaper discovery locator associated with both **Robert G.**
  and **Robert T. Drake** was not attributed to either. **Barrine
  Drake's** contemporary photograph is not an employment record.
  **Hayword A. Drain** remains spelled as printed. None of the three
  Drayton files was assigned work or a family relationship by proximity
  in the index.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,923 / 23,933 |
| Profiles with a verified named employer | 757 / 23,933 (3.1630%) |
| Profiles with a verified affiliation or status | 1,853 / 23,933 (7.7424%) |
| Profiles assessed for archival follow-up | 22,983 / 23,933 (96.0306%) |

**1,010** profiles lack a recorded source inspection, including **44**
on page 125. Dispositions: **556** verified employer, **441** earlier
employer, **3,558** occupation/status only, **362** completed, **1,150**
no reliable result after protocol, **11,996** archival review, **3,960**
identity review, **258** temporal review, **656** conflicting, **2**
blocked by source access, **214** candidate found, **780** in progress,
and **0** not started. Claim counts: **2,113** confirmed, **6,971** high,
**4,658** medium, **535** low, **514** conflicting, and **5** unresolved.
There are **717** possible duplicate groups, **739** conflict flags,
**12,486** citations, **7,635** unique documents, and **36,971**
claim-to-source links.

**854** Python tests passed. SQLite integrity and foreign-key checks
passed, and the private checkpoint retains all **29** new attempts.

The public site remains on [verified Batch 1215](release_batch_1215.md);
no Batch 1216 site build was run and there is no new verified oil-company
employment. Resume from private `research/backups/batch1216-page124-closed.sqlite`,
or replay on the corrected Batch 1215 release database:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page124-closeout_batch-1216_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 125 --limit 50
```
