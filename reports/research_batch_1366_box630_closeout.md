# Batch 1366: Box 630 documentary review

Reviewed **24** filings at **230/86/39/01**: printed p. **382**, rows
**24–46**, and p. **383**, row **1**. Rendered columns confirm the
literal notes `Extract fr`, `Docume`, `file retai` and `French`,
and retain the unfamiliar printed grades `SP(P)1c` and `WAE`.
The Box 630 Radaszewski row remains distinct from the Box 629 row and
retains its pre-existing link to the same person. Neither row inherits
the spelling-conflicted Army chronology.

## Findings

- **Emmy C. Rado.** The [official OSS director's roll list](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=41)
  names Emmy Rado in **Roll 32, File 105**. The [Heideking and Mauch
  archival study](https://www.ifz-muenchen.de/heftarchiv/1992_4_4_heideking.pdf#page=14)
  independently identifies her as wartime OSS staff. The [Columbia finding aid](https://www.library-archives.cumc.columbia.edu/sites/default/files/finding-aids/M-0020_Bernard%20finding%20aid%20complete%20web%20version_2.pdf#page=51)
  uses Emmy Krissler Rado; the [Geneva school inventory](https://hets.hesge.ch/sites/hets/files/inline-files/liste_des_tds_1919-1985v1%20%281%29.pdf#page=15)
  indexes a 1945 refugee-study diploma work by Emmy Crissler-Rado
  (**TDS 188**). The indexed C is not expanded as a fact.
  [Swiss public radio](https://www.srf.ch/kultur/gesellschaft-religion/in-geheimer-mission-codename-isolde-eine-schweizerin-stand-am-anfang-des-cia)
  reports pre-recruitment paid refugee research at the **United States
  Committee for the Care of European Children**, earlier social-work
  study in Geneva, and work at an unnamed Brussels orphanage. The
  [NYHS committee inventory](https://findingaids.library.nyu.edu/nyhs/ms111_childrens_aid_society/contents/aspace_ref12_qhd/)
  confirms the organization's formal historical name and a path to
  the 1940 correspondence; it does not itself confirm her hire.
  The employer claim remains **qualified medium**. The report dates
  recruitment to 1941, before the [formal creation of OSS](https://www.archives.gov/research/military/ww2/oss/timeline)
  on 13 June 1942; neither a direct transfer nor a predecessor-agency
  appointment is assigned. The thesis inventory is not a verified
  date of prior school attendance.
- **Aldo L. Raffa.** [Mikkel Dack's dissertation](https://www.academia.edu/107545275/Questioning_the_Past_The_Fragebogen_and_Everyday_Denazification_in_Occupied_Germany)
  describes the former Georgetown instructor and locates a wartime
  biographical file: **RG 331, SHAEF G-5 Information Branch Historical
  Section, Entry 47, Box 119, Doc. 5601/620**. An [Army documentary
  history](https://webdoc.sub.gwdg.de/ebook/p/2005/CMH_2/www.army.mil/cmh-pg/books/wwii/civaff/ch14.htm)
  reproduces a memo of **1 November 1943** from Major Raffa.
  Neither establishes his exact teaching dates or a direct transition
  to OSS. The [1952 American University notice](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/AB7AB9CCCBD084070A3539DAED9467C4/S0003055400286954a.pdf/appointments_and_staff_changes.pdf#page=5)
  records a later teaching role. Georgetown remains the qualified
  earlier employer, not the immediate OSS predecessor.
- **Six Army entries.** The [Army file](https://catalog.archives.gov/id/1263923)
  gives exact matches for Clarence T. Rader (**1 December 1942**),
  Vjekoslav Radic (**20 March 1944**), Alan R. Rado (**24 August 1942**),
  Harold R. Raemer (**20 November 1942**, reserve entry only),
  Charles C. Raftell (**5 May 1943**) and Peter Rago (**24 May 1943**).
  Their broad coded categories do not identify an employer. Radic's
  maritime category does not select a specific ship, rank or employer;
  Raemer's student category does not name a school or prove activation.
  Edwin R. Raddatz's reserve card has a surname discrepancy. The
  Eugene Radzikowski and Nathan Raenoff conflicts remain unresolved.
  No disputed card was used for a role or date.

## Checkpoint and verification

Added **24** research attempts, **15** affiliations and **16** claims
(**1 high**, **15 qualified medium**). Raffa's existing affiliation and
two claims were amended under their original keys. The batch added
**40** net claim-to-source links and **2** organizations. Dispositions:
**12** archival review, **6** temporal review, **2** identity review,
**2** conflicting, and **2** documented earlier employer findings.

All **23,978** printed index rows remain linked. All **23,932** active
profiles have a documented attempt, source inspection and archival
assessment. **805** have a verified employer (**3.3637%**) and
**2,098** have a verified affiliation (**8.7665%**); **12,033** remain
in archival-review status. There are **15,336** citations and **8,976**
distinct source documents. See the [coverage report](research_coverage.md)
for counts by confidence and status. Inspection is not completed
historical research.

SQLite integrity, foreign keys, immutable printed-field and row-link
checks, and idempotent re-import passed. All seven [200-profile audit](profile_audit.md)
checks passed. The Python suite ran **1,272** tests; the one private
fixture skipped by discovery passed separately. Ten staged public
profiles were checked directly. The export contains **15,955** public
claims, and **67** assets passed manifest verification (**193,511,008
bytes**; SHA-256 `b08ceffc834e8e23d62906ff11c53c3fea78664ebd4fb14366d1d4e8ea2482ac`).
No unexpected full identifiers were found in **69** public artifacts.
The site was not built or deployed for this batch; its public dataset
remains the [Batch 1360 release](release_batch_1360.md).

Resume from the private `batch1366-box630-recheck.sqlite` checkpoint
or replay the reviewed bundle into a private copy of Box 629:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box630-closeout_batch-1366_2026-12-05.json
```

Next: **Box 631**, **23** printed filings on p. **383**, rows **2–24**,
archive location **230/86/39/02**.
