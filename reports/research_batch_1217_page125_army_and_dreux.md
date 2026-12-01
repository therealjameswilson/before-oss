# Batch 1217: page 125 Army and documentary review

**9** profiles received a first recorded source inspection. The evidence
bundle contains **11** cited findings (**9** high, **2** qualified), and
the ledger contains **7** candidate decisions. The previously inspected
Martin L. Druckenmiller filing was checked but not counted again.

- **William B. Dreux:** a [National Park Service recruitment
  history](https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm)
  describes an Army infantry lieutenant interviewed after officer
  training at Fort Benning in June 1943. The [same institutional
  history's theater overview](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  identifies the indexed captain and places first documented OSS
  training in fall 1943. The Army is recorded as the date-bounded
  immediate affiliation; no exact order date is inferred. The
  [1939 alumni register](https://archives.nd.edu/Alumnus/VOL_0017/VOL_0017_ISSUE_0005.pdf#page=22)
  separately documents a Notre Dame A.B. in 1933. The recruitment history
  calls him a New Orleans lawyer, but the date of his separately
  documented Hurley & Dreux practice is not established for this period.
- **Raymond P. Drymalski:** the [Chicago City Council
  resolution](https://chicityclerk-stage.s3.us-west-2.amazonaws.com/s3fs-public/document_uploads/journals-proceedings/1993/032693.pdf#page=13)
  and [1943 election report](https://draugas.org/archive/1943_reg/1943-04-08-DRAUGASo.pdf#page=8)
  place his election as city treasurer before Navy entry. This is
  recorded as the last documented civilian office, not an OSS
  assignment or a proven resignation from public office. His earlier
  city, county and federal legal appointments are separate from the
  elected office and from Northwestern law school. Exact dates for
  those earlier jobs and his first OSS duty remain open.
- **Robert L. Drinan**, **Henry J. Dubaniewicz**, and **George N.
  Dubina** have dated Army civilian categories for stenography/typing,
  cooking and machine-shop work, respectively. The last named role is
  a broad group; none establishes a named company. No biography of
  Robert Frederick Drinan was transferred.
- **Howard W. Dreyer's** reserve entry names no workplace or usable
  civilian occupation. **Raymond G. Dube** and **John L. Dubois**
  remain identity holds. **Clisby B. DuBose's** spacing-only Army
  lead is not enough to establish an occupation or a separate identity
  link to the 1937 newspaper item.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,932 / 23,933 |
| Profiles with a verified named employer | 758 / 23,933 (3.1672%) |
| Profiles with a verified affiliation or status | 1,856 / 23,933 (7.7550%) |
| Profiles assessed for archival follow-up | 22,992 / 23,933 (96.0682%) |

**1,001** profiles still need a recorded source inspection, including
**35** on page 125. Dispositions: **557** verified employer, **441**
earlier employer, **3,562** occupation/status only, **362** completed,
**1,150** no reliable result after protocol, **11,997** archival review,
**3,963** identity review, **258** temporal review, **656** conflicting,
**2** blocked by source access, **214** candidate found, **771** in
progress, and **0** not started. Claim counts: **2,113** confirmed,
**6,980** high, **4,660** medium, **535** low, **514** conflicting,
and **5** unresolved. There are **717** possible duplicate groups,
**739** conflict flags, **12,497** citations, **7,641** unique
documents, and **37,005** claim-to-source links.

All **854** Python tests and SQLite integrity and foreign-key checks
passed. The private checkpoint contains all **9** new attempts.

No physical dossiers were inspected. The site remains on
[verified Batch 1215](release_batch_1215.md). No new oil-company
employment or site deployment was added in this checkpoint.

Resume from private `research/backups/batch1217-page125-dreux-drymalski.sqlite`
or replay on the Batch 1216 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page125-army-and-dreux_batch-1217_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1217_page125_army.csv
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 125 --limit 50
```
