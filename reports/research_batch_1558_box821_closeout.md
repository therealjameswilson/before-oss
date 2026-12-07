# Batch 1558: Box 821 documentary review

Reviewed **35** filings at **230/86/43/01**: p. 493
rows **24, 28–31, 33–46** and p. 494 rows **1–11,
13–17**. The protected Army comparison found **6**
name-agreeing cards, **1** differing surname with
independent biographical corroboration, and **7**
misses (**4** exact, of which **1** is shared, and
**3** padded). Literal band checks returned leads
for **18** filings; none reached the cap.

- **Joseph Wechsberg.** The Army card spells the
  name Wachsberg. The private field, 1907 birth
  year, Moravian birthplace under the wartime
  Czechoslovakia code, and writing category agree
  with the [Library of Congress finding aid](https://findingaids.loc.gov/exist_collections/ead3pdf/mss/2009/ms009303.pdf#page=3)
  and the documentary biography. The card's
  November 1943 date is not assumed to be the
  date of the earlier call-up described by the
  [Ritchie History Museum](https://www.ritchiemuseum.org/post/joseph-wechsberg-epicurean-master-of-cultural-commentary).
  His [June 1943 byline](https://www.newyorker.com/magazine/1943/06/19/the-corsican-express)
  documents contribution rather than staff
  employment. Freelance writing remains the last
  documented civilian work before U.S. service.
  Earlier Czech reporting, law, government and
  military roles are separate; no firm is inferred
  from the legal role, and no immediate OSS
  predecessor is asserted.
- **Frank R Weber.** The concordant intake
  dates Army entry to April 1941. The
  [July 1944 order](https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT_0060.pdf#page=1)
  corroborates the wartime identity but does not
  name a civilian laboratory or the first OSS unit.
  Seven civilian occupation observations in the
  box no longer carry artificial civilian end dates
  derived from Army card dates.
- **Frances Webb and Hartwick E Weberg.** The
  [Northwestern finding aid](https://findingaids.library.northwestern.edu/repositories/6/resources/917)
  documents the Frances Webb Leishman candidate's
  graduation; the [wartime newspaper account](https://lmgraphic.com/sites/default/files/April%201%2C%202020.pdf#page=3)
  reports a Hartwick Weberg's posting to England.
  Neither has a sufficient independent bridge to
  assign the candidate's role to the OSS filing.
- **John D Webster and the Roland filings.** Both
  John D Webster rows were verified as already
  linked to one person by an agreeing protected
  field. The annotation on the linked Box 828
  row was refreshed; its printed rank, note, box
  and linkage did not change. Roland E Wechsberg
  and Roland E Weschler retain their conflict
  without transferring roles between them.

Box outcomes: **15** identity review, **12** chiefly
archival, **6** occupation-only, **1** conflicting,
and **1** retained verified-employer queue status.
No person or row was merged in this batch.

## Verification and continuation

The bundle reproduced byte for byte. Reimport did
not duplicate attempts. Independent imports and the
export input agreed across **10** tables, and all
six outside-cohort checks plus SQLite integrity and
foreign-key checks passed. The **1,820** Python
tests and **200-profile** structural audit passed.
The staged profiles passed scoped content checks,
all **67** manifest assets verified, and **69**
public artifacts had zero unexpected occurrences
of protected identifiers.

[Coverage](research_coverage.md): **23,978** printed
rows linked to **23,930** active profiles.
**48,403** documented attempts, **847** verified
employer profiles (**3.5395%**), **2,388** verified
affiliation profiles (**9.9791%**), **9,975** chiefly
archival, **19,468** citations and **10,818** distinct
source documents. Source inspection and archival
assessment each cover all active profiles, not the
full protocol or physical examination of every file.

Claims meeting the employer analytics' named
employment or self-employment criterion before
confidence and publication filters: **112** confirmed,
**1,212** high, **423** medium, **13** low, **8**
conflicting and **2** unresolved.

This is a local checkpoint and public-data staging,
not a Pages deployment. The last confirmed hosted
release is [Batch 1554](release_batch_1554.md), Box 817.
Resume from `research/backups/batch1558-box821-audited.sqlite`.
SHA-256: `2e50379d3eceefe9714d1d4c828786c947ea74ae798733e8c9e6da6c5c6a56df`.
Next: [Box 822](../research/box822-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box821-closeout_batch-1558_2026-12-07.json
```
