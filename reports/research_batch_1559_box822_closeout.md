# Batch 1559: Box 822 documentary review

Reviewed **31** printed filings at **230/86/43/01**:
p. 494 rows **18–46** and p. 495 rows **1–2**.
The Army comparison found **7** concordant exact
cards, **2** concordant padded leads and **3**
misses (**2** exact and **1** padded). Literal-name
searches returned leads for **15** filings; none was capped.

- **Clarence Weems Jr.** A [1931 Vanderbilt alumni notice](https://www.pikearchive.org/wp-content/uploads/2017/11/PKA_SD_1931_DEC.pdf#page=48)
  documents work at the Congressional Library (Library
  of Congress), separate from his university studies.
  [Robert S. Kim's account](https://providencemag.com/2016/10/lost-cause-the-american-christians-of-north-korea-in-the-second-world-war/)
  distinguishes February 1942 civilian intelligence
  work, July 1942 commissioning and March 1943 OSS
  entry. The [February 1945 embassy memorandum](https://history.state.gov/historicaldocuments/frus1945v07/d21)
  corroborates his OSS identity but calls him a Navy
  officer. Neither that description nor the May 1942
  civilian MIS address establishes the uniformed
  billet at transfer. The Beaird lead points to Kim's
  book, pp. 67–68. Those pages and an independent
  directory entry were not inspected, so no
  oil-company claim is published.
- **Clair H Weeks.** [Cal State Fullerton OH 2536](https://coph.fullerton.edu/collections/OHP_18_OSS%20Finding%20Aid.pdf#page=9)
  documents Disney, Signal Corps and OSS for the
  interviewee. It does not select either printed
  filing. One has a protected field with no exact
  Army match; the other has no field to compare.
  Both are preserved without assigning the documented
  career to either row.
- **Numa A Wehrle.** [Grillo's compilation](https://www.researchgate.net/publication/408305605_Database_for_Volunteer_Ambulance_Units_in_the_Battle_of_France_1940),
  p. 471, records an earlier ambulance volunteer
  affiliation for Andre Numa Wehrle. The identity is
  qualified, as the protected comparison missed and
  the author's related narrative is not independent.
  No paid work or direct transfer to OSS is claimed.
- **Arthur J Wedler and earlier Army entries.** A
  [War Department award listing](https://www.6thinfantry.com/wp-content/uploads/2020/06/medal-of-honor-awards-posthumously-WWII_Part1.pdf#page=49)
  confirms his protected link and wartime grade, not
  his initial OSS assignment. Earlier Army entry is
  documented for John W Weeden, Michael K Weese and
  John E Wehrum. Seven occupational observations
  no longer carry artificial civilian end dates.
- **Other open leads.** The Smithsonian appointment
  of Joseph E Weckler Jr. is not a person-specific
  OSS bridge. Herbert A Weger's padded card postdates
  OSS dissolution; William H Weick's padded card is
  not confirmatory. Both Wei filings remain separate,
  and `Chinese` is kept as printed, not used as a rank.

Box outcomes: **14** identity review, **9** chiefly
archival, **7** occupation-only and **1** verified
employer. No source row or person linkage changed.

## Verification and continuation

The bundle reproduced byte for byte; reimport did
not duplicate attempts. Independent imports and the
export input agreed across **10** tables. All six
outside-cohort comparisons and SQLite integrity and
foreign-key checks passed. The **1,820** Python tests
and **200-profile** audit passed. All **67** staged
manifest assets verified and **69** public artifacts
had zero unexpected protected-identifier matches.

[Coverage](research_coverage.md): **23,978** rows
linked to **23,930** active profiles with at least
one documented source inspection and archival-need
assessment each. There are **48,434** attempts,
**848** verified-employer profiles (**3.5437%**),
**2,392** verified-affiliation profiles (**9.9958%**),
**9,961** chiefly archival, **19,492** citations and
**10,832** distinct source documents. Recorded
inspection does not establish a completed protocol
or a physical examination of every original file.

Named employment or self-employment claims before
confidence and publication filters: **112** confirmed,
**1,213** high, **423** medium, **13** low, **8**
conflicting and **2** unresolved.

The checkpoint is local. The last verified hosted
release is [Batch 1554](release_batch_1554.md), Box 817.
Resume from `research/backups/batch1559-box822-audited.sqlite`.
SHA-256: `63f806b71b3b0ed27039de66daee16132929a0ccf640a26e74b0ec4b1a25bfb6`.
Next: [Box 823](../research/box823-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box822-closeout_batch-1559_2026-12-07.json
```
