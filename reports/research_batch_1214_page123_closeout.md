# Batch 1214: page 123 source-inspection closeout

The last **29** outstanding profiles on printed page 123 have a recorded
source inspection and individualized decisions on evidence and follow-up.
All **46** page 123 originals now have source inspections: **25** identity
reviews, **11** archival reviews, **4** occupation or status dispositions,
**3** verified employer dispositions, **1** completed, **1** temporal
review, and **1** conflict. Physical personnel dossiers were not inspected
in this batch, and source inspection is not equivalent to a completed
prehistory.

- **Roger Dow:** the initial [Russian Review article](https://www.jstor.org/stable/125427)
  and a paper credited to him in the [Harvard University Archives finding
  aid](https://hollisarchives.lib.harvard.edu/download_collection_pdf/hua12007.pdf#page=81)
  document two distinct instances of authorship in 1941. The [OSS
  personnel paragraph](https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100470001-2.pdf#page=80)
  and [October 1945 correspondence](https://s3.amazonaws.com/cul-hydra/nur/nur00880/pdfs/nur00880.pdf#page=77)
  identify him with the same indexed wartime work. The recorded earlier
  affiliations describe authorship, not paid employment or a documented
  immediate predecessor. The first federal agency and posting in 1942
  remain to be verified.
- **Verda M. Dougherty:** the [1941 George Washington University
  yearbook](https://archive.org/details/gwu_cherry_tree_1941/page/n74/mode/1up)
  lists Verda Dougherty among the Chi Upsilon Epsilon Chapter alumnae. The
  facing heading and roster were visually checked. Later USGS records
  give the initialized name in a geology context; they do not establish
  earlier USGS employment. The match remains probable and the qualified
  claim establishes neither a university degree nor university employment.
- **Charlotte B. Dow** is not assigned a role from Roger Dow's career.
  The Smith College lead lacks a class date and independent OSS link.
  **Paul Douglass** is not assigned the American University presidency
  from a name match. **John Dowditch III** retains the original spelling
  and suffix; alternative spellings are discovery leads only. Saved
  newspaper leads without independently corroborated identity remain
  unverified, rather than being treated as either facts or full protocol
  failures.

Together with Batches 1210–1213, the working database adds **82** source
inspections and **25** cited findings after the [Batch 1209 public
release](release_batch_1209.md). There is no newly verified oil-company
employment or site deployment in this checkpoint.

| Working coverage | Count |
| --- | ---: |
| Index rows linked | 23,978 / 23,978 |
| Active profiles with a recorded attempt | 23,933 / 23,933 |
| Active profiles with a recorded source inspection | 22,881 / 23,933 |
| Profiles with a verified named employer | 755 / 23,933 (3.1546%) |
| Profiles with a verified affiliation or status | 1,848 / 23,933 (7.7216%) |
| Profiles assessed for archival follow-up | 22,941 / 23,933 (95.8551%) |

**1,052** profiles still lack an inspection, including **42** on page 124.
Research dispositions: **554** verified employer, **441** earlier employer,
**3,552** occupation/status only, **362** completed, **1,150** no reliable
result after protocol, **11,987** archival review, **3,935** identity review,
**258** temporal review, **656** conflicting, **2** blocked by source
access, **224** candidate found, **812** in progress, and **0** not started.
Claim counts: **2,113** confirmed, **6,964** high, **4,655** medium,
**535** low, **514** conflicting, and **5** unresolved. There are **717**
possible duplicate groups, **739** conflict flags, **12,462** citations,
**7,615** unique documents, and **36,933** claim-to-source links.

All **854** Python tests passed, as did SQLite integrity and foreign-key
checks. Resume from private `research/backups/batch1214-page123-closed.sqlite`
or replay on the Batch 1213 checkpoint:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page123-closeout_batch-1214_2026-12-01.json
python3 -m scripts.list_source_inspection_gaps --database CHECKPOINT --page 124 --limit 50
```
