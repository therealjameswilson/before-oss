# Batch 1199: Michael Formichelli's Army-to-OSS chronology (working data)

The [OSS board minutes of May 1, 1944](https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=3),
paragraph V, record that Michael Formichelli entered the U.S. Army in
April 1942, was commissioned through the Engineer Officer Candidate
School at Fort Belvoir in November 1942, and received an OSS assignment
in April 1943. The [Army's installation history](https://home.army.mil/belvoir/3415/5681/8934/Fort_Belvoir_Host_to_History__2010_2nd_Ed.pdf#page=27)
corroborates the school's historical name and location, not his individual attendance.

The name and first-lieutenant grade agree with
[index page 151, row 21, Box 244](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=151).
The protected field agrees after accounting for a leading zero in the
available board transcription, and is not reproduced. The high-confidence
affiliation is the Army at the branch level; the exact former unit and
duty station are unknown. This does not put Fort Belvoir immediately
before OSS or establish a civilian employer. Adjacent personnel's
civilian descriptions were not transferred to Formichelli.

Working database: **23,978/23,978** original rows linked across
**23,933** active profiles; **23,841 (99.6156%)** have a recorded
attempt, **747 (3.1212%)** a verified named employer,
**1,821 (7.6087%)** a verified affiliation, and **22,623 (94.5264%)**
an archival follow-up assessment. **92** await a first review:
**25** on page 151, **44** on page 152 and **23** on page 444.
**984** remain in progress and **11,916** require archival review.

Claim grades: **2,113 confirmed**, **6,922 high**, **4,612 medium**,
**535 low**, **514 conflicting**, and **5 unresolved**. There are
**12,280** citations and **7,486** unique source documents.
SQLite integrity, foreign keys, the protected-field check, and all
**829** Python tests passed. Only the working evidence changed; the
[verified page 150 release](release_batch_1198_page150.md) remains live.

Resume from the private `research/backups/batch1199-page151-formichelli.sqlite`,
or import this bundle into a copy of the
[page 151 Army checkpoint](research_batch_1199_page151_army.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page151-formichelli_batch-1199_2026-12-01.json
```

Next, finish the 25 first reviews on page 151. The wartime treatment of
Theodore S. Fornowski is an identity lead, not earlier employment.
For Formichelli, Box 244 should be checked for civilian work before
April 1942 and the Army posting immediately before OSS.
