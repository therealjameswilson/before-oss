# Batch 1151 — Page 241 Army comparison

This checkpoint saves **16** individually documented follow-ups.
Page 241 now has **24 of 46** individually reviewed outcomes.
**20** remain in progress and **2** still have discovery candidates
to assess. These groups had earlier activity; this is not an increase
in first-attempt coverage.

## What the records support

Two independent local passes over the official
[Army Enlistment Records](https://catalog.archives.gov/id/1263923)
verified the pinned **9,200,232-record** file: one compared the exact
indexed fields, the other counted competing names without retaining
military identifiers. **17 of 20** exact comparisons returned a hit,
with **13 accepted** and **4 held as probable**. The accepted set
includes two existing reviews of George C. Karakitsos and Monroe
Karasik; those profiles gained no duplicate attempts or claims.

The separately labeled leading-zero comparison yielded one hit in
six short fields. It led to a different name and was rejected for
Leonard A. Kasabucki. His original filing and short field remain
unchanged; this is not a determination that he did not serve.
The three exact misses and five short-field misses did not change
any existing case status, including the independently sourced
Karamessines chronology.

The [Army occupational codebook](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf)
supports **8** occupational observations and **3** student observations.
Cyril V. Karadjoff's April 1941 record gives the airplane mechanic or
repairer category, and Edmund J. Karchesky's January 1942 record gives
sales clerk. Both predate formal OSS establishment. The other nine
observations are qualified: Army dates do not date first OSS duty.
The source records do not establish a named employer, school, exact
work dates or immediate predecessor for any of these profiles.

William J. Karges's date field is not a valid calendar date, and
several Army entries have the same initials. William J. Karp and
Michael Karpach have competing namesakes. James T. Karzes's Army
candidate lacks the indexed middle initial. These four candidates
require corroboration and provided **no** public claims. NARA's
[digitization history](https://www.archives.gov/publications/prologue/2006/spring/aad-ww2.html)
explains why damage and transcription ambiguity remain possible.

## Working checkpoint

- **23,978/23,978** original rows linked; **21,879/23,933** profiles with
  a saved attempt (**91.4177%**); **2,054** still await a first attempt.
- **679** people with a verified named employer (**2.8371%**);
  **1,590** with broader verified affiliations (**6.6435%**).
  Eleven new cited claims: **2 high** and **9 qualified medium**.
- **20,623** profiles assessed for archival follow-up (**86.1697%**);
  **11,500** have archival review as their research status.
- All **17** candidate decisions imported as intended. All **634**
  Python tests, SQLite integrity and foreign-key checks, and the
  **200-profile** automated audit passed.
- No public deployment; [the live release still covers page 240](release_batch_1150.md).

Resume from the checkpoint `research/backups/batch1151-page241-army.sqlite`
under the active research folder. To reproduce the private checks, run
`scripts.compare_reviewed_army_fields` with `--page 241 --include-short`
and `scripts.count_army_name_candidates` with `--page 241` against the
pinned NARA ZIP. Pass both number-free check files and the synchronized
private checkpoint to `scripts.generate_batch1151_page241_army`.
Next: targeted institutional, press, and OSS roster research for the
**22** remaining page 241 entries. A negative Army field search is not
a substitute for that research. See [current coverage](research_coverage.md).
