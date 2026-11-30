# Batch 1118 — page 208 first-review closure

All **46** printed lines on page 208 in Boxes 334–335 retain distinct
profiles. **45** first reviews were added in this batch; Roger
Hilsman's earlier review was preserved. The original printed spellings
were visually checked in the source PDF. The official Army comparison
used **9,200,232** bulk records; a name-only result was not treated as
a match. Of the eight saved Army candidates, seven were accepted for
identity and one remains plausible, not attributed. Five civilian
occupation observations name no employer.

- **Watts Hill:** the [opening review](research_batch_1118_page208_watts_hill.md)
  separates earlier work at Durham Bank & Trust Company from the
  immediate COI affiliation.
- **Herbert H. Hilscher:** the [University of Alaska Anchorage finding aid](https://archives.consortiumlibrary.org/collections/specialcollections/hmc-1001/)
  records Hearst newspaper employment beginning in 1938. It also names
  his 1942 editorship at a shipyard newspaper. The latter is an
  affiliation, not a separately established payroll relationship or
  immediate predecessor to OSS.
- **Lovering Hill:** the [AFS correspondence finding aid](https://www.afsroots.org/all/story/library/4-ww2/Geller2/ww2dox3.html)
  and [AFS institutional account](https://afs.org/2017/03/30/julian-allen-lifelong-volunteer-man-of-mystery/)
  record his volunteer work in Paris. A
  [1936 State Department dispatch](https://history.state.gov/historicaldocuments/frus1936v03/d13)
  identifies his occupation as a Paris lawyer, without naming a firm.
  The indexed spelling **Lorering** remains unchanged in the source row.
- **Martin A. and Marttin M. Himler:** a
  [1941 masthead](https://misc.bibl.u-szeged.hu/75708/1/hu_b1_mhd_1183_1941_03_06.pdf)
  names Martin Himler as editor; the
  [National Register nomination](https://npgallery.nps.gov/NRHP/GetAsset/NRHP/91001667_text)
  documents his coal venture. The middle-initial discrepancy is
  unresolved, so the earlier roles are a qualified lead on the
  Martin A. profile only. Neither filing was merged or classified
  as oil-industry employment.
- **Kalo A. Hineman:** the
  [July 24, 1986 Congressional Record](https://www.govinfo.gov/content/pkg/GPO-CRECB-1986-pt12/pdf/GPO-CRECB-1986-pt12-7-1.pdf)
  documents a 1943 veterinary degree, Army Veterinary Corps service,
  and OSS service, but not the sequence of wartime assignments. Farming
  since 1947 is postwar. His college is an educational affiliation.
- **Boundaries:** James R. Hilty's padded match records a 1939 Army
  entry without a unit or employer. Joseph C. Hindman's 1946 record
  is not used as occupational evidence before OSS. Arthur S. Hines's
  damaged Army name field remains unresolved. The Getty finding aid's
  Margaret Hill is a possible identity, not a confirmed link.

## Working coverage

- Index: **23,978/23,978** rows linked to **23,934** active person
  entities; **715** possible duplicate groups.
- Saved research attempt: **20,527/23,934 (85.7650%)**. **3,407**
  still await first review, and prior attempts do not necessarily
  settle identity or chronology.
- Verified named employer: **643 (2.6866%)** people. Verified
  affiliation: **1,466 (6.1252%)** people.
- Archival follow-up assessed: **19,279 (80.5507%)** people.
  **11,192** carry `requires_archival_review`, not an assertion of
  file inspection.
- **9,915** claim-linked citations across **5,798** source documents.
  The [coverage report](research_coverage.md) preserves the complete
  status and general claim-confidence counts. For the conservative
  named-employer relationship rule, excluding uncertain chronology,
  the stored claim counts are **86 confirmed**, **843 high**,
  **296 medium**, **3 low**, **2 conflicting**, and **0 unresolved**;
  these are claim counts, not people or publication counts.

The closing pass adds **29** individual dispositions: **13** require
identity review and **16** require archival review. None was upgraded
to a verified employer from a name-only or postwar result. In
particular, the 1947 Sylvania photograph of a Mildred Hilton and the
1946 and 1962 items for Homer Hilton Jr. do not establish earlier
employment for the indexed people.

Resume from the private `batch1118-page208-release.sqlite` checkpoint.
To reproduce from the saved Watts Hill opening checkpoint:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page208-army-careers_batch-1118_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1118_page208_army_careers.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page208-focused_batch-1118_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page208-closing_batch-1118_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```

Continue with printed page 209 and the existing identity, temporal
and archive follow-up queues.
