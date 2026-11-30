# Batch 1115 — page 205 opening checkpoint

Three first reviews are saved locally for p. 205, Box 330. Two identify
earlier named employers; none establishes immediate pre-OSS affiliation
or the last civilian employer before service.

- **Stewart W. Herman Jr. (row 13):** the
  [Gettysburg College finding aid](https://archives.gettysburg.edu/repositories/4/resources/241)
  and an [April 1941 newspaper](https://oregonnews.uoregon.edu/lccn/sn85042470/1941-04-04/ed-1/seq-1.pdf)
  document his American Church in Berlin pastorate, reported to have
  begun in 1936. [His March 1945 letter to OSS](https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100200004-8.pdf)
  describes his separate earlier work with the American Embassy in
  Berlin. The observations need not be mutually exclusive. The
  formal embassy title, final church date, and timing of later
  wartime assignments remain open.
- **Philip I. Hershkovitz (row 31):** a
  [Field Museum biography](https://libsysdigi.library.uiuc.edu/OCA/Books2008-11/studiesinneotrop/studiesinneotrop39fiel/studiesinneotrop39fiel.pdf)
  documents paid work as an undergraduate assistant at the University
  of Michigan Museum of Zoology in 1931–32. It does not specify pay for
  his earlier University of Pittsburgh assistantship. His recorded
  [Smithsonian scholarship](https://siarchives.si.edu/collections/auth_per_fbr_eacp393)
  funded fieldwork in Colombia in 1941–43; neither the scholarship nor
  the later Field Museum curator appointment is classified as a
  pre-OSS employer.
- **Arne I. Herstad (row 32):** an exact name and nonshared protected
  field link the October 29, 1942 [Army record](https://catalog.archives.gov/id/1263923).
  The Army code book documents a semiskilled construction occupation,
  not a company or an employment interval. The
  [NPS chapter](https://www.nps.gov/parkhistory/online_books/oss/chap7.pdf)
  references his August 1943 wartime letter. Group-level recruitment
  history does not prove Herstad's individual earlier unit.

Working coverage: **23,978/23,978** index rows linked;
**20,348/23,934 (85.0171%)** people with a saved attempt;
**637 (2.6615%)** with a verified named employer;
**1,441 (6.0207%)** with a verified affiliation; and
**19,113 (79.8571%)** assessed for archival follow-up. **3,586**
first reviews remain across the index, **42** on p. 205. SQLite
records **9,758** citations across **5,676** source documents.
This checkpoint is not part of the Batch 1114 public release.

Among stored claims linked to named employment (excluding self-employment
and unnamed occupations), there are **76 confirmed**, **767 high**,
**281 medium**, **2 low**, **1 conflicting**, and **0 unresolved**.
These are claim counts, not unique people or publication totals. The
[coverage report](research_coverage.md) gives all claim and research
statuses. SQLite integrity and foreign-key checks and all **527** Python
tests passed for this checkpoint.

Resume from the private Batch 1115 opening checkpoint. To replay,
start from Batch 1114, run the official Army comparison for page 205,
then import the generated evidence bundle and candidate-review CSV.
Retain all disputed candidates for review; only Herstad's Army match
is accepted in this checkpoint.

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite army-bulk-match --file /absolute/path/to/ASNEF.FIN.zip --source-page 205 --include-waac-prefix
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page205-opening_batch-1115_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1115_page205_opening.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
