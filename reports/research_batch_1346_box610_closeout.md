# Batch 1346: Box 610 documentary review

**December 5, 2026.** Reviewed all **31** filings at location 230/86/38/06:
[printed p. 372, row 14 and rows 16–45](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=372).
Row 15 is Box 609 and is not in this batch. Redacted page crops verify
the printed names, grades and location, including the literal fragments
**Also Nor**, **Docume**, **Extracte**, and **Extract fr**. No original
Box 610 personnel jacket was opened.

- **Abraham Polonsky.** Independent accounts document earlier English
  teaching at **City College of New York**, work at an unnamed corporate
  law firm, and employment by **Gertrude Berg** writing for *The Goldbergs*.
  The archive distinguishes his Mercury Theatre writing from employment
  by a named broadcaster and records labor organizing as a qualified
  occupation without a named union. A writing contract with Paramount
  before his overseas posting does not establish when he entered studio
  employment relative to joining OSS. The existing Paramount claim was
  revised in place, removing the last-civilian and date-bounded assertions.
  [Film career study](https://www.sensesofcinema.com/2005/great-directors/polonsky/),
  [Turner Classic Movies biography](https://www.tcm.com/articles/208820/abraham-polonsky-profile),
  [Television Academy interview](https://interviews.televisionacademy.com/interviews/abraham-polonsky).
- **Magda Marie Pollaczek.** [Qinna Shen’s Bryn Mawr interview](https://www.brynmawr.edu/bulletin/magda-tisza-43)
  documents library jobs during her 1940–43 studies. They are separate
  from student status, scholarships and her subsequent **Dana Hall**
  teaching appointment. Dana Hall remains the last documented civilian
  employer before her 1944 OSS work. The library’s exact title and
  employment dates remain unverified.
- **Daniel Pomeranz and Thomas Polgar.** French defense archives
  cross-reference Pomeranz’s [individual dossier](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=170)
  and [administrative Resistance file](https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_P.pdf#page=554).
  The papers do not establish a term of service or earlier civilian
  work. Polgar’s [documented earlier accounting studies](https://www.washingtonpost.com/national/thomas-polgar-cia-official-during-the-fall-of-saigon-dies/2014/03/31/f11d6f36-b6a5-11e3-a7c6-70cf2db17781_story.html)
  are separate from Army service; no particular school or employer
  is assigned.
- **Army entry and occupation limits.** Eleven linked Army records were
  checked; two entry dates demonstrably precede OSS (Leonid Polevoy and
  Robert E. Pollack in May 1942). Peter Polychronopo’s Army surname is
  longer than the printed field. On Demetrios N. Polyzos’s card the
  first name is damaged; the protected field and [OSS roster](https://ossog.info/balkans/greek_08.html)
  corroborate identity. Neither difference automatically proves a
  second person or permits a named employer to be inferred.
- **Earlier codebook correction.** The Army occupation code **9-02**
  means automobile manufacturing, not aircraft construction (**9-03**).
  [The original table](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=174)
  confirms the label for Polevoy and corrects Andrew S. MacDowell’s
  earlier Batch 1033 claim in place. The linked MacDowell card was
  rechecked, with the prior identity decision and absence of a named
  employer unchanged.

Added **30** cited claims (**6 high**, **24 qualified medium**),
revised **2** extant medium claims, and recorded **31** research
outcomes. The bundle includes **80** claim-to-source links. Batch
dispositions: **1** verified-employer outcome, **1** earlier-employer
outcome, **13** temporal reviews, **1** identity review, and **15**
archival reviews. The research database contains **14,959** citations
to **8,807** distinct documents.

All **23,978** source rows remain linked to **23,932** active profiles
with documented source inspections and archival assessments. This does
not mean each pre-OSS history is complete. **801 (3.3470%)** have verified
employment or self-employment, **2,066 (8.6328%)** have a verified
affiliation, and **12,199** remain in requires-archival-review status.

SQLite integrity, foreign keys, repeat import, frozen source fields and
row-to-person mappings, targeted public claim checks, and the
[200-profile audit](profile_audit.md) passed. **1,175** Python tests
passed in the checkout; the one database-dependent test passed
separately against the private checkpoint. All **11** files in this
update passed a protected-reference scan. The
[public snapshot](release_batch_1341.md) is unchanged.

Resume from the private `batch1346-box610-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 609 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box610-closeout_batch-1346_2026-12-05.json
```

Next: **Box 611**, **23** filings at the same location, printed
p. 372 row 46 and p. 373 rows 1–22. Begin with [NARA’s Pomrenze profile](https://text-message.blogs.archives.gov/2013/12/19/seymour-j-pomrenze-a-national-archives-monuments-man/)
and the [1945 Foreign Service Journal](https://afsa.org/sites/default/files/fsj-1945-01-january_0.pdf#page=10)
lead for DeWitt C. Poole; verify each person’s sequence separately.
