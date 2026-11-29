# Batch 1077 opening checkpoint: direct OSS personnel-board evidence

Reviewed November 29, 2026 (America/New_York). The working database is
two first reviews ahead of the Batch 1076 public snapshot.

- **John Giannaris, page 167 row 25, Box 270.** May 1944
  [OSS board proceedings](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full),
  physical PDF p. 58, item LXV, match the indexed name and nonshared
  protected field. The board explicitly names **Montgomery Ward** as
  his civilian employer. It gives no job title, employment dates or
  store, and does not establish that it was his last civilian job.
  The board records his Army entry in November 1942, commission in July
  1943 and OSS assignment that September. This is an immediate military
  affiliation at branch level, not an immediate civilian employer.
  The [National Park Service account](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  corroborates the lieutenant's OSS service; it is not evidence for his
  precise preceding unit.
- **Andrew C. Ippoliti, page 224 row 46, Box 363.** The same board
  proceedings, physical PDF p. 55, item L, match his indexed initials
  and a nonshared protected field. They document Army entry as an
  officer in August 1942 and OSS assignment on August 15, 1943. No
  civilian employer or specific preceding Army unit appears in the
  entry.

The board is useful for further research because it dates individual
recruitment paths and sometimes names civilian employers. Its two
neighboring entries for Gilbert O. Backman and Lon Peyton describe
separate men: the Backman field matches the index's Backman line,
but the board's Peyton field does not match Peyton's index line,
which uses Backman's field. Reconcile the two separate folders before
assigning Peyton's recorded bank-clerk occupation. The Robert S. Nowell
entry also matches a field shared with the separately printed Robin
S. Nowell; do not merge the two or transfer the earlier role without a
folder cross-reference. No claims from those three leads were imported
in this checkpoint.

## Reproduction and resume

`python3 -m scripts.generate_batch1077_giannaris_bundle` and
`python3 -m scripts.generate_batch1077_ippoliti_bundle` reproduce
the two saved outcomes, three affiliations and three confirmed claims
with eight source links. Evidence SHA-256 values, in the same order:

- `b41f1b418186c926af55df90435d8f749b1a81be060e599e452bf873d1f03976`
- `be27b0be1589745bbcfd4901e37ec152d54e6d84970773b9da4ee46976642941`

Both trial imports, all 235 Python tests and the working SQLite
integrity and foreign-key checks passed. No authenticated Catalog API
calls or physical file consultation occurred.

Working coverage: **23,978/23,978 source rows** and **23,935 active
profiles**; **18,627** attempted (77.8233%); **1,308** verified
affiliations (5.4648%); **581** verified employer findings (2.4274%);
**17,481** assessed for archival follow-up (73.0353%).
There are **5,308** not started, **1,262** in progress, and **10,691**
requiring archival review. The database has **34,004** logged attempts,
**8,696** source registrations and **4,941** distinct documents.
Claim confidence: 2,061 confirmed, 5,815 high, 3,569 medium,
288 low, 487 conflicting, and two unresolved.

Resume research at page 167 with **45** unstarted profiles. Compare
the separately printed Lawrence J. Gibbeney and Lawrence J. Gibboney
entries, as well as Hoyt B. Gibbon and Hoyt B. Gibbons. Do not normalize
the spelling variants into a single person without independent evidence.
The current Army review queue already has 18 candidates for the page:
15 name agreements and three name differences; all 18 fields are
nonshared in the existing checkpoint. The 1940
[District of Columbia National Guard roster](https://worldwartwoveterans.org/wp-content/uploads/2022/03/National-Guard-of-the-District-of-Columbia-Washington-DC-1940.pdf)
is an additional lead for Louis Gevinson, not yet tied to the index as
an individual military assignment.
