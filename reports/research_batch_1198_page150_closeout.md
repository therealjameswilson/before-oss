# Batch 1198: page 150 closeout

All **46** [original rows](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=150)
are retained as distinct profiles with recorded outcomes. The batch
adds **43** first reviews and **8 cited claims**: **1 high** and **7
qualified medium**. The three earlier profiles for Corey Ford,
Franklin L. Ford and John Ford are retained. The published index
spelling was checked against the facsimile; no physical dossier
was examined.

- **Tze Ching Fong** is named in the
  [University of Wisconsin Regents’ September 1941 minutes](https://asset.library.wisc.edu/1711.dl/VQNTLWYSEUNFD9D/E/file-49a19.pdf?dl=#page=19)
  as a chemical engineering instructor for 1941–42. This is a
  documented appointment but only a **probable** match to the
  ungraded OSS filing. The 1945 Shell listing has no start date;
  neither the timing nor the identity justifies an Oil Companies entry.
- **Ian Forbes Jr.** is named as a Bachelor of Science candidate
  in agriculture in the [June 7, 1941 commencement program](https://archive.hshsl.umaryland.edu/bitstream/10713/3875/1/1938-1948.pdf#page=63).
  A separately dated wartime roster corroborates his identity.
  The candidate listing is education, not employment or proof of
  conferral. The **Fontaine** and **Foltz** training dates are
  recorded separately from unknown first OSS assignment dates; Foltz
  is a probable identity. See the
  [documentary checkpoint](research_batch_1198_page150_documentary.md)
  for those citations and **Chamrat Follett’s** photograph follow-up.
- The [Army checkpoint](research_batch_1198_page150_army.md)
  reviewed **8** exact candidates (**4 accepted**, **4 held**).
  It records four qualified Army occupation categories, none a
  named employer, and retains the conflict between the printed
  **Ferard F.X. Foley** and the unmatched given name in the Army record.
- The last **30** first reviews save case-specific reasons for
  deferring identification or referring the record for archival
  follow-up. They add no affiliation claims. The Oregon real-estate
  lead for **Anne Forbes**, the wartime naval lead for **Donald Georg
  Forbes**, and the archaeologist **James Alfred Ford** are not jobs
  assigned to the indexed people.

Page dispositions: **25** identity reviews, **12** archival review
outcomes, **2** temporal reviews, **5** occupation-only outcomes,
**1** source conflict, and **1** existing verified employer outcome.

| Coverage | Count |
| --- | ---: |
| Original index rows linked | 23,978 / 23,978 (100%) |
| Active profiles with a recorded attempt | 23,821 / 23,933 (99.5320%) |
| Verified named employer | 747 / 23,933 (3.1212%) |
| Verified affiliation | 1,819 / 23,933 (7.6004%) |
| Assessed for archival follow-up | 22,603 / 23,933 (94.4428%) |

Working queue: **112** not started; **984** in progress; **282**
candidate found; **3,726** need identity review; **258** need temporal
review; **551** verified employer found; **436** documented earlier
employer; **3,502** occupation only; **647** conflicting sources;
**1,156** no reliable result after protocol; **2** blocked by source
access; **11,915** require archival review; **362** marked completed.
An attempt is not a finished prehistory.

There are **717** possible duplicate groups, **730** profile conflict
flags, **12,268** citations and **7,478** distinct evidence documents.
Claim grades: **2,113 confirmed**, **6,919 high**, **4,600 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. SQLite integrity,
foreign keys and all seven checks in the 200-profile structural audit
passed. **825** Python tests passed. The release matched **67** public
assets against its manifest and verified all **23,933** profiles in
**26** shards plus **8** former routes. **78** browser checks passed,
including **30** accessibility checks. All internal links resolved
across **25,904** pages; **54,484** distinct external URLs were
inventoried, not all fetched. The redaction scan found **0** unexpected
full identifiers across **25,976** public artifacts.

The initial local copy of static data ran out of disk space. The
partial, rebuildable local output was removed, then the same hashed
public data was linked into the temporary local build to run checks.
This did not alter the tracked site files or the Pages build workflow.

## Resume

Use private `research/backups/batch1198-page150-final.sqlite`, or
replay the closeout on the
[documentary checkpoint](research_batch_1198_page150_documentary.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page150-closeout_batch-1198_2026-12-01.json
python3 -m oss_research --db CHECKPOINT build-public-data
```

First reviews remain on pages **151 (45)**, **152 (44)** and
**444 (23)**. Keep follow-up cases distinct from unattempted profiles,
and verify any pre-OSS Shell start date before classifying Fong's lead.
See the [verified public release](release_batch_1198_page150.md).
