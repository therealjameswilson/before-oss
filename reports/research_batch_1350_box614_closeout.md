# Batch 1350: Box 614 documentary review

**December 5, 2026.** Reviewed all **24** filings at location
230/86/38/06: [printed p. 374, rows 25–35 and 37–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=374)
and [p. 375, rows 1–3](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=375).
Redacted page images confirmed the names, grades, the literal notes
`British A` and `Extract fr`, and the Box 615 Stanley Potochnik
filing between Box 614 entries on p. 374. No original Box 614
personnel jacket was opened.

- **Leendert (Leen) Pot.** [Tony Bijkerk’s study](https://www.olympischeerziehung.de/media/modul/m1_6_1.pdf#page=10)
  identifies reserve artillery officer training at Ede in **1929**,
  followed by unfinished engineering studies in Delft. It dates his
  departure from **N.V. Cemsto** to military recall in **1939** and
  demobilization to **1940**. The existing Cemsto employment claim was
  updated in place: Cemsto remains his last documented civilian
  employer before military recall, not his immediate pre-OSS assignment.
  The source does not name the Delft institution or establish a degree.
- **Resistance and liaison.** [Museum Engelandvaarders](https://digitaalmonument.museumengelandvaarders.nl/namen/yevlfu-gzkjbt-tjgw2v)
  documents Pot joining the resistance in 1942; Bijkerk follows his
  leadership and handover of Groep Kees before leaving in 1943. The
  museum dates his arrival in England to August 17, 1943, not the
  effective date of his London liaison appointment. The London start
  date was removed from the structured date field. A
  [Wassenaar account](https://wassenaarders.nl/2025/04/16/wassenaarse-verhalen-uit-de-tweede-wereldoorlog-afl-15-leen-pot-een-bijzonder-persoon-uit-het-verzet/)
  reports earlier liaison work in Sweden and later cooperation with
  OSS. The Swedish role is qualified; neither source supplies a dated
  individual OSS transfer.
- **Edward G. Posniak.** A [November 1944 *Greenbelt Cooperator* item](https://www.greenbeltnewsreview.com/issues/coop19441124.pdf#page=3)
  describes discharge as a private first class, commissioning as a
  second lieutenant, and an OSS assignment. The matching 1943 Army
  card applies only to the first indexed filing. The second has a
  different protected reference: the transition is a plausible
  explanation for two records, not proof. The two entities remain
  separate. The [1948 State Department memorandum](https://history.state.gov/historicaldocuments/frus1948v04/d346)
  documents later work, not an early employer.
- **Seven Army cards.** Exact protected-field and name matches support
  seven entry or reserve dates and civilian classifications. Alric
  C. T. Pottberg’s **May 1941** Army entry precedes OSS; the authors,
  editors and reporters category does not identify a publication or
  employer. The cards record broad groups for Philip Poskanzer,
  Edward G. Posniak (first filing), Donald L. Posson, Lloyd F. Postel,
  Harry M. Pote and Julius A. Potter. Postel’s code indicates student
  status, not a named school; the reserve cards do not prove activation.
- **Separate Potochnik filings.** The unnumbered entries in Boxes 614
  and 615 remain separate pending direct corroboration. Neither is
  attributed a namesake’s career.

Added **19** claims (**3 high**, **16 qualified medium**) and revised
**2** existing claims. The bundle includes **50** claim-to-source links.
Batch dispositions: **15** archival reviews, **7** temporal reviews,
**1** identity review, and **1** retained verified-employer finding.
The batch adds **1** verified affiliation profile and no newly verified
employer profiles. The database holds **15,025** citations to **8,832**
distinct documents.

All **23,978** source rows remain linked to **23,932** profiles.
All have documented source inspections and archival assessments.
**801 (3.3470%)** have verified employment or self-employment,
**2,074 (8.6662%)** have a verified affiliation, and **12,163** remain
in requires-archival-review status. An inspection is not a completed
pre-OSS history.

SQLite integrity, foreign keys, repeat import, frozen index fields,
unchanged row-to-person mappings, targeted public projections and all
seven checks in the [200-profile audit](profile_audit.md) passed. **1,195**
Python tests passed in the checkout; one private-database test passed
separately. The 11 files in the update passed the protected-reference
scan. The [public snapshot](release_batch_1341.md) was not rebuilt or
redeployed.

Resume from the private `batch1350-box614-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the
Box 613 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box614-closeout_batch-1350_2026-12-05.json
```

Next: **Box 615**, **35** filings at the same location, printed
p. 374 row 36 and p. 375 rows 4–37. Compare the Potochnik and Davis
B. Powell filings individually and check the Hoover and CIA
discovery leads for Joti Povnsobhon without assuming a corrected spelling.
