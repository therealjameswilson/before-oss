# Batch 1130 — page 220 first-review closure

**46/46** printed rows now have a saved first review: **45** new first
reviews since Batch 1129 was published, while Stuart H. Hughes had been
reviewed earlier. The page contains one verified employer finding and one
documented earlier employer finding, three occupation-only findings,
27 entries needing identity review, four needing temporal review, nine
requiring archival review, and one conflict. A saved attempt is not a
completed full protocol. No physical files were pulled.

- The [1944 board interview](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=11)
  records Hugh S. Gary's April 16, 1943 transfer to OSS from the G-2 staff,
  102nd Infantry Division, and earlier employment as a department-store
  floor manager. It does not name the store or establish this was the last
  civilian job. The confirmed identity and claims apply to the page 163
  Hugh S. Gary filing only. The differently named Gary Hugo filing on page
  220 retains the documented possible conflict; no alias or claims were
  carried over.
- An [aircrew roster](https://www.armyaircorps-376bg.com/pow_internees_evadees.html),
  [aircraft-loss compilation](https://aviationarchaeology.gr/wp-content/uploads/2015/12/B-24-Liberator-losses-in-Greece-1942-1945.pdf),
  and [Kent State dissertation](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=kent1271704826&disposition=inline#page=173)
  support Wallace C. Hughling's dated co-pilot role with the 376th
  Bombardment Group. A protected comparison field agrees. The sources do
  not establish a formal OSS appointment and differ on the squadron; the
  role remains qualified, not an immediate predecessor.
- [Yale's H. Stuart Hughes papers](https://as13dev-new.library.yale.edu/4084.pdf)
  give a relevant full name and military chronology. Henry S. Hughes and
  Stuart H. Hughes share a printed grade and box, so their separate
  profiles now share a possible-duplicate label. No claims were copied.
- The Army comparisons add three dated occupation categories and two
  qualified student observations, without identifying employers or
  institutions. In a targeted scan of five seven-digit fields, two
  matched after left-padding. William C. Huff's dated Army entry has an
  unknown civilian code; John P. Hulka's comparison is after OSS
  dissolved. Three non-matches do not rule out military service.
- Earlier appointments for Frederick Seymour Hulse, verified separately
  from the dates in dispute, are in the [opening report](research_batch_1130_page220_opening.md).
- Public protected-identifier duplicate labels are now derived only from
  public member IDs. This changes labels for 152 profiles in 85 groups
  without exposing or altering the underlying private identifiers.

## Coverage

- **23,978/23,978** linked index rows; **23,933** active person entities,
  including **2,060** confirmed and **4,619** high-confidence identities;
  **716** possible duplicate groups and **631** recorded conflicts.
- **2,545** classified commissioned, **7,758** classified noncommissioned
  or civilian, and **13,630** without a determination of commissioned
  status.
- **21,067 (88.0249%)** with a saved attempt; **2,866** await first review.
- **661 (2.7619%)** with a verified named employer; **1,507 (6.2967%)**
  with a verified affiliation. Named employer claim counts (not unique
  people): **90** confirmed, **851** high, **309** medium, **4** low and
  **2** conflicting.
- **19,758 (82.5555%)** assessed for archival follow-up, with **11,354**
  specifically requiring it.
- **10,299** citations across **6,063** unique documents. Across all claim
  types: **2,099** confirmed, **6,355** high, **4,007** medium, **531** low,
  **509** conflicting, and **5** unresolved. Full status counts are in
  the [coverage report](research_coverage.md).

Resume from the private `batch1130-page220-closing.sqlite` checkpoint,
or replay into a copy of the page 220 opening database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page220-army_batch-1130_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1130_page220_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page220-closing_batch-1130_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
