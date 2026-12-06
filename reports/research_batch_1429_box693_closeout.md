# Batch 1429: Box 693 documentary review

Visually verified **5** filings on [p. 417, row 46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=417)
and [p. 418, rows 1–4](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=418).
All are at `230/86/40/03`. Only the second Robert Scott
filing carries the literal note `empty`. It does not prove
the absence of surviving correspondence and does not apply
to the adjacent initialized Robert F. Scott filing.

## Documentary decisions

- **Winston M. Scott.** Original University of Alabama
  faculty rosters for [1932–33 (printed p. 18)](https://digitalcollections.libraries.ua.edu/digital/collection/u0002_0000024/id/8623)
  and [1933–34 (printed p. 17)](https://digitalcollections.libraries.ua.edu/digital/collection/u0002_0000024/id/10188)
  both give the title **Assistant in Commercial Mathematics**.
  The first lists an Alabama B.S. in Education; the second
  lists an Alabama M.A. They establish earlier employment
  and separate educational credentials, not payroll dates
  or an uninterrupted appointment. The [Briscoe Center
  finding aid](https://txarchives.org/utcah/finding_aids/03249.xml)
  corroborates his Alabama teaching, reports graduate study
  in algebra at Michigan, and dates his FBI entry to **March
  17, 1941**. No precise Michigan degree date or teaching job
  is assigned. The long gap between the dated Alabama
  faculty evidence and the FBI appointment does not establish
  the university as the final civilian employer. The [CIA
  review](https://www.cia.gov/resources/csi/studies-in-intelligence/volume-52-no-3/the-intelligence-officers-bookshelf/)
  explicitly places FBI service before OSS recruitment;
  arrival in London in June 1944 is not the effective transfer date.
- **Jean B. Scotto.** An [editorial note to the
  Tillion–Massignon correspondence](https://tpsalomonreinach.mom.fr/files/original/8e5743cb4f0e96391936c9f534fa3029ffdbbee4.pdf#page=11)
  documents the compatible Jean Scotto candidate's 1936
  ordination, early vicarage at an unnamed parish in central
  Algiers, and later wartime American military connection.
  [Persée](https://femenrev.persee.fr/authority/845164)
  corroborates ordination and diocese. Neither source
  authenticates the Box 693 affiliation, nationality or
  branch. The earlier religious appointment is qualified,
  not a confirmed employer or the final position.
- **Charles B. Scovil.** [Contemporary Episcopal notices](https://digitalarchives.episcopalarchives.org/the_witness/pdf/1925_Watermarked/Witness_19251015.pdf#page=11)
  identify a chaplain at Minnesota with the same uncommon
  name. No document bridges that person, the Guard lead,
  and the unranked wartime filing. Neither career is assigned.
- **Robert F. Scott and Robert Scott.** No eligible exact
  Army fields exist for these Box 693 filings. The initialized
  name yields **30** literal leads; the uninitialized name
  saturates the bounded search. No Army chronology, employer
  or duplicate linkage was assigned to either profile.

## Coverage and validation

Added **5** attempts and **3** new affiliations and claims
(**1** high and **2** medium); revised **2** existing
affiliations and their claims in place. The reviewed bundle
carries **14** claim-source links and **15** citations.
Box dispositions: **2** identity review, **2** primary
archival review and **1** verified named employer. Replay
was idempotent. SQLite integrity and foreign keys passed.
No printed records, memberships, organizations or earlier
claim IDs were dropped.

All **23,978** printed rows remain linked to **23,930** active
profiles. The checkpoint contains **44,900** attempts,
**16,726** citations and **9,662** distinct documents.
Index linkage, documented attempt, source inspection and
archival assessment cover **100%** of their respective
denominators. Verified named employers remain **821**
(**3.4308%**); verified affiliations remain **2,222**
(**9.2854%**). **11,365** profiles have primary archival-review
status. See [confidence and disposition counts](research_coverage.md).

The GitHub Pages-compatible build has **26,273** HTML files:
**26,272** directory-index routes plus the stand-alone 404
page. No route was lost. The **23,930** direct profiles in
**26** shards and **11** former profile redirects match the
exports. All internal links resolve; **55,805** external URLs
were inventoried, not all fetched. All **67** manifest assets
matched (**203,904,285** bytes), and the public-identifier scan
found no unexpected matches across **26,345** artifacts.
Manifest SHA-256:
`cb59a36681ede73d02b3f9479ab8a925f0376be71254c7f1574f3a750e7f815d`.

The Python suite ran **1,534** tests with one checkpoint-dependent
skip; all **4** tests in that module passed separately on the
populated checkpoint. The automated 200-profile audit and
the static type checks passed. **84** browser checks passed
across desktop, phone and tablet: **6** Box 693, **9** Box
692 regression, **33** core, **6** analysis and **30** axe.
The [Batch 1424 public release](release_batch_1424.md)
and Oil Companies page were independently rechecked over HTTPS;
the new snapshot is staged, not deployed.

Replay on a private copy of the Batch 1428 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box693-closeout_batch-1429_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 694](../research/box694-opening_2026-12-06.md), **34** filings.
