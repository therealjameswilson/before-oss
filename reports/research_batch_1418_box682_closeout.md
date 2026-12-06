# Batch 1418: Box 682 documentary review

Visually checked **27** Box 682 filings at `230/86/40/02`:
[p. 411](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=411)
rows **37–46** and
[p. 412](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=412)
rows **1–16 and 18**. Row 17 prints **686** and is excluded from
the cohort. The existing Elwood Schexmayder/Schexnayder link across
those two boxes stays intact. The obituary puts Shell Oil **after**
wartime service; it remains outside pre-OSS oil-employer data.

## Evidence and decisions

- **Hildegarde R. Marsales / Hildegarde R. Scheibe.** The spelling
  and initial on the [Box 485 row](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=296)
  and Box 682 row join the personal chronology in her
  [family obituary](https://www.cressfuneralservice.com/obituaries/hildegarde-scheibe).
  The official University of Wisconsin minutes document a
  [paid 1943 German Department summer appointment](https://asset.library.wisc.edu/1711.dl/JVIDJAKT5PDR68X/E/file-64542.pdf?dl=#page=25)
  under R. Marsales and a
  [1947 German appointment](https://asset.library.wisc.edu/1711.dl/OSKCPO43RD3678P/E/file-c6ff6.pdf?dl=)
  under R. Scheibe. The latter corroborates the name and
  specialty, not pre-OSS employment. The obituary's M. is
  retained as a documented variation. Both index rows now link
  to the existing Marsales profile, and the former Scheibe URL
  redirects there. Earlier Knox School teaching, graduate study,
  and the paid university appointment remain distinct. The 1943
  appointment is the last documented employer and probable
  immediate affiliation; these sources give neither the exact
  appointment title nor the day of transition to OSS.
- **Francis W. Schehl / Franz Schehl.** Gudrun Wlach's
  [archival study](https://www.austriaca.at/0xc1aa5572%200x0040f5eb.pdf#page=30)
  dates the ancient-history appointment at Graz to **1936–38**
  and Bristol research to **1939–40**. The
  [Graz memorial](https://stolpersteine-graz.at/stolpersteine/schehl-franz/)
  describes Bristol scholarship support; it is not counted as
  employment. Portsmouth Priory School remains the documented
  last civilian employer and immediate predecessor.
- **Paul Scheffer.** [Neue Deutsche Biographie](https://www.deutsche-biographie.de/gnd117185736.html)
  dates the Dutch news bureau correspondence from **1916**,
  the Berliner Tageblatt correspondence from **1919**, and his
  editor-in-chief appointment from **April 1934**. A
  [December 20, 1936 notice](https://sbc.org.pl/Content/371256/PDF/iv4459-1936-51-0001.pdf#page=11)
  names him as the editor and describes a prospective reporting
  move. The two roles are separated. NARA's
  [Entry 210 finding aid](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=109)
  establishes the OSS link, not an exact hiring date. None of
  the three earlier affiliations is labeled the final one.
- **Army field and duplicate review.** The automated comparison
  returned four literal agreements and four disagreement flags.
  Two flagged names agree on the full protected field and
  personal initials and are explained by a surname transposition
  (**Schenider/Schneider**) and token split (**Scheur**).
  **Two** flags are genuinely different names; those records stay
  conflicting. Four full-field searches and four shorter-field
  searches missed. Edward L. Scheaf's exact card is from **October
  27, 1945**, after OSS dissolution, and does not establish his
  pre-OSS role. The Stanford L. Schewel filings stay separate:
  the [1945 Visitors notice](https://afsa.org/sites/default/files/fsj-1945-07-july_0.pdf#page=65)
  and one shared literal Army lead cannot allocate a career to
  either row. Alfred D. Schiaffo's
  [Signal Corps candidate roster](https://www.armysignalocs.com/classes/ww2/42_10.html)
  is shown as a qualified observation, not an employer or confirmed
  commissioning date.

## Coverage

Added **27** attempts, **16** affiliations, **17** claims and **25**
citation records; revised **2** existing affiliations and **3**
existing claims. Box outcomes: **11** archival, **5** identity
and **5** temporal reviews; **2** conflicts; **3** verified
employer and **1** documented earlier employer statuses.

All **23,978** source rows remain linked. The identity review
changes the active-profile denominator from **23,931** to
**23,930** with one additional historical redirect. All active
profiles have a logged attempt, source inspection and archival
assessment. The database records **44,637** attempts, **16,495**
citations, and **9,584** unique source documents. Verified
coverage is **819** named employers (**3.4225%**) and **2,202**
affiliations (**9.2018%**). **11,529** profiles have primary
archival-review status. [Exact status and confidence counts](research_coverage.md).

SQLite integrity, foreign keys and the 200-profile automated
audit passed. The only row moved was p. 411 row 44, as specified
by the review decision. A two-way comparison found no changes
to printed fields. Replays preserve a single supersession and
do not duplicate decisions, attempts, or claims. A test replay
matched all compared table fields except update timestamps.

The staged `/before-oss` build contains **26,260** HTML routes.
All prior routes remain: **23,930** direct profiles in **26**
shards, **11** former profile redirects, and a redirect from
the old Cooperstown Knox School organization URL. The latter
preserves navigation without double-counting the same job.
All internal links resolve; **55,746** external targets were
inventoried, not all fetched. No unexpected protected-identifier
matches were found in **26,332** artifacts. All **67** manifest
assets matched (**202,198,117** bytes); manifest SHA-256:
`b093b00f655c9a46818299dc2cc35167b7578d3ec1fe87af400e2ca5b88217a8`.
This validates a staged snapshot, not a new Pages deployment.

The Python suite ran **1,490** tests with one checkpoint-dependent
skip; that test file passed separately against the populated
checkpoint. All **72** targeted browser cases passed across desktop,
phone, and tablet, including **30** axe checks and both old-URL
redirects. The public Box 681 release was independently rechecked:
its manifest still matched, and the Oil Companies page returned
HTTP 200.

To replay on a private copy of the Batch 1417 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box682-closeout_batch-1418_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-review-decisions \
  research/box682-identity-decisions_batch-1418_2026-12-06.csv
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: **Box 683**, **24** filings on p. 412, rows **19–42**.
