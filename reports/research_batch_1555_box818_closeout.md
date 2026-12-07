# Batch 1555: Box 818 documentary review

Reviewed **32** printed filings at **230/86/42/07**,
p. 491 rows **31–46** and p. 492 rows **1–16**.
The protected comparison found **8** agreeing Army
records and **3** padded misses. **18** filings had
separate literal name leads; none was capped.
No people or source rows were merged.

- **Abbott Washburn.** The [Eisenhower Library finding aid](https://www.eisenhowerlibrary.gov/sites/default/files/finding-aids/pdf/washburn-abbott-papers.pdf#page=2)
  documents his 1937 start at General Mills.
  [Broadcasting](https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1975/1975-08-11-BC.pdf#page=57)
  and a [presidential statement](https://www.reaganlibrary.gov/archives/speech/accordance-personal-rank-ambassador-abbott-washburn-while-serving-region-2)
  date Navy service from 1942 to 1945. The pre-service
  job segment ends in 1942, not his full tenure at
  General Mills. The [obituary](https://www.washingtonpost.com/archive/local/2003/12/19/abbott-washburn-88-dies/d2dd2e4f-b4ef-4e0a-b9c7-a055c4c14f30/)
  puts his OSS detail in the Navy but gives no first
  posting or effective date of the detail.
- **Frank S Watanabe.** The nonshared October 1941
  Army record establishes branch-level service before
  OSS existed. A sales-clerk category identifies
  neither a store nor a work interval. The three
  Watanabe filings remain distinct.
- **Armitage Watkins.** The [Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1943-pt1/pdf/GPO-CRECB-1943-pt1-21-1.pdf#page=13)
  documents a 1943 OWI affiliation without determining
  the sequence with OSS. [Agency correspondence](https://aynrand.org/archives/letters/letter-221/?dpage=1)
  documents postwar work; it does not establish a
  pre-OSS employer. The office's proprietor is not
  identified as the separate Ann Watkins filing.
- **John J Wask, Martin J Waters Jr. and Agnes M
  Wathley.** The indexed [Navy rating](https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/u/uniforms-usnavy/insignias-us-navy-uniform.html)
  does not date a posting. A [postwar officer list](https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-10.pdf#page=25)
  is an identity lead for Waters, not a wartime
  assignment. [The obituary for a possible Wathley match](https://lakevillejournal.com/agnes-wathley-kelly)
  does not date the government job or supply a
  second identity marker.

Outcomes: **1** verified-employer status, **8**
occupation-only statuses, **15** needing identity
review and **8** chiefly archival. Frank's existing
occupation-only queue status is retained pending
his unit and recruitment chronology.

## Verification and continuation

The bundle reproduced byte for byte. Repeat import,
independent replay and the export input matched on
**10** tables. All six outside-box checks passed.
**1,820** Python tests and the **200-profile** structural
audit passed. The staged data contained all **32**
profiles and preserved the scoped claim distinctions;
**67** manifest assets matched and **69** public
artifacts had zero unexpected protected identifiers.

[Coverage](research_coverage.md): **23,978** linked
printed rows, **23,930** active profiles with documented
source inspections, **48,311** attempts, **847**
verified-employer profiles (**3.5395%**), **2,381**
verified-affiliation profiles (**9.9499%**) and
**10,016** chiefly archival profiles. All **23,930**
were assessed for archival need, not physically
examined. **19,419** citations lead to **10,790**
unique source documents.

Claims attached to named employment or self-employment:
**117** confirmed, **1,236** high, **441** medium,
**16** low, **8** conflicting and **2** unresolved.
Counts include all publication statuses.

This checkpoint is local. The live site is
[Batch 1554](release_batch_1554.md), through Box 817.
Resume from `research/backups/batch1555-box818-audited.sqlite`.
SHA-256: `7a5a290292bf0c75d6a444fcbfdf8e8dc23e2fd437de262e01ab414ccf3f67b8`.
Next: [Box 819](../research/box819-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box818-closeout_batch-1555_2026-12-07.json
```
