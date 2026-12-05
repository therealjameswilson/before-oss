# Batch 1347: Box 611 documentary review

**December 5, 2026.** Reviewed all **23** filings at location
230/86/38/06: [printed p. 372, row 46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=372)
and [p. 373, rows 1–22](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=373).
Redacted crops verified the box boundaries and printed names and notes,
including `French`, `Netherla`, `Note rea`, `Also Pou`, `Also Joh`,
`Also Pov`, `Extract fr`, and the indexed spelling `Margeret`. No
original Box 611 personnel jacket was opened.

- **DeWitt C. Poole Jr.** Signed State Department records attest that
  Poole was [U.S. consul in Moscow on September 4, 1918](https://history.state.gov/historicaldocuments/frus1918Russiav01/d626)
  and [chief of the Division of Russian Affairs in Washington on December 27, 1921](https://history.state.gov/historicaldocuments/frus1921v02/d793).
  These are dates he is documented holding the posts, not dates of
  appointment or departure. The Princeton directorship and immediate
  pre-OSS Foreign Nationalities Branch assignment remain separate.
- **Seymour J. Pomrenze.** The [NARA biography](https://text-message.blogs.archives.gov/2013/12/19/seymour-j-pomrenze-a-national-archives-monuments-man/)
  distinguishes graduate history studies at the University of Chicago,
  including a master’s, from paid WPA and National Archives work and
  subsequent Army service. The new claim is student status, not
  university employment or a completed doctorate. The existing paid
  archival roles and 1944 OSS assignment chronology are unchanged.
- **Army entries and occupational groups.** Four exact linked Army cards
  record Jick Pon (general farmers), Curt L. Ponger (the combined jewelers,
  watchmakers, goldsmiths and silversmiths group), Ralph Ponton (elevator
  operators), and Burnell Poole Jr. (student). The cards do not identify
  any civilian employer or Burnell Poole’s school. Ralph Ponton’s
  November 1941 Army entry predates the OSS; it does not explain the
  truncated `Netherla` note or establish his last assignment before OSS.
- **Unresolved links.** Clayton C. Pond’s candidate card has a surname
  discrepancy and a December 1945 date, after OSS dissolution. Floyd S.
  Pool’s conflicting name evidence remains unresolved, with no occupation
  attributed. The Northwestern finding-aid lead does not establish that
  the economist named Kenyon Poole is the person indexed here, and the
  aid itself was not accessible on review. The `Extract fr` note is not
  expanded.

Added **11** cited claims (**2 confirmed**, **2 high**, **7 qualified
medium**) and **25** claim-to-source links across **23** research
outcomes. The batch retains **14** archival reviews, **4** temporal
reviews, **2** identity reviews, **1** conflict, **1** earlier-employer
outcome and **1** verified-employer outcome. It adds one verified
affiliation profile, but no newly verified employer profile. The
research database contains **14,976** citations to **8,815** distinct
documents.

All **23,978** source rows remain linked to **23,932** active profiles.
All active profiles have documented source inspections and archival
assessments; this does not mean each person’s pre-OSS history is
complete. **801 (3.3470%)** have verified employment or self-employment,
**2,067 (8.6370%)** have a verified affiliation, and **12,193** remain in
requires-archival-review status.

SQLite integrity, foreign keys, repeat import, frozen source fields and
row-to-person mappings, targeted public claim checks, and the
[200-profile audit](profile_audit.md) passed. **1,180** Python tests
passed in the checkout; the one database-dependent test passed
separately against the private checkpoint. The [public snapshot](release_batch_1341.md)
is unchanged.

Resume from the private `batch1347-box611-recheck.sqlite` checkpoint.
To reproduce it, apply the reviewed bundle to a private copy of the Box
610 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box611-closeout_batch-1347_2026-12-05.json
```

Next: **Box 612**, **33** filings at the same location, printed p. 373
rows 23–46 and p. 374 rows 1–9.
