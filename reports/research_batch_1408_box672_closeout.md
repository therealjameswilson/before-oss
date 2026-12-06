# Batch 1408: Box 672 documentary review

Visually checked all **30** filings at `230/86/39/07`:
[printed p. 406](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=406),
rows **20–46**, and [printed p. 407](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=407),
rows **1–3**. The notes cells are empty. Printed spelling, grades,
row membership, person links, and duplicate-group membership were
unchanged. Six rows received derived identity-status updates and
16 received derived identity-evidence updates.

## Findings

- **Yoneo Sakai.** The 1948 [Pacific Citizen](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.026_%2308_Feb_21_1948.pdf#page=3)
  account names **International Graphic Magazine** and **Rafu Shimpo**
  before **Asahi Shimbun**, then the Navy language school at Boulder
  before OSS. It dates the Navy start to December 1, 1942 but prints
  an Asahi end of December 6, 1942. These dates overlap; no exact
  Asahi payroll end or exclusive handoff is claimed. The [UCLA
  inventory](https://cdn.calisphere.org/data/13030/sv/ft2h4n99sv/files/ft2h4n99sv.pdf#page=4)
  provides distinct Navy, language-school and OSS files to check;
  a separate Army language-school folder is not a second name for Boulder.
- **Hans Sahl.** The [Deutsche Biographie](https://www.deutsche-biographie.de/sfz109546.html)
  names four earlier Berlin press affiliations: **Das Tage-Buch**,
  **Montag Morgen**, **Berliner Börsen-Courier** and **Neue Montags-Zeitung**.
  These are documented publication contributions, not proven payroll
  positions. [Brigitte Bruns's archival study](https://doi.org/10.5771/9783869169200-11)
  identifies his Marseille work with **Centre Américain de Secours**
  as interviewing, through March 1941. The [Marbach finding aid](https://www.dla-marbach.de/find/opac/id/BF00012700)
  provides archival context for the refugee organization. Pay and an
  immediate OSS predecessor remain unverified.
- **Education and assignments.** A [contemporary profile](https://osssociety.org/pdfs/Behind%20the%20Lines%20Series%20Compilation.pdf#page=66)
  supports Jerry Sage's Washington State education before Procter &
  Gamble sales and full-time military duty. Richard and William Salant's
  school records are distinct from their legal, naval, and economic
  appointments. The government faculty catalogue gives George Saharov's
  UCLA degree without a date and documents Russian teaching in 1944
  without an OSS sequence. The forestry directory reports earlier
  degrees for Songe S. Sakornbut, but the postwar Duke thesis does
  not identify his 1941 or 1942 school.
- **Army field comparisons.** Of **14** full fields, **8** agree in
  name, **4** give other or variant names, **1** disagrees on the
  middle initial, and **1** misses. The shorter comparison misses.
  Two agreeing James W. Sain cards support **one** January 1942
  intake. The filling-station-or-parking-lot occupational category
  does not name an oil company. Other accepted cards document broad
  legal, waiting, bellman, machine-shop, cooking, or student categories;
  Edward Saldana's reserve date is not an activation date.
- **Conflicting filings.** Louis Salamacha shares the printed field
  with **Stanley F. Szalamacha** of Box 762; the Army card names the
  latter, not Louis. Both filings are retained. Matthew Sakowski's
  literal lead differs from the printed field by one digit. Henry
  Sajma/Sajna and Vitaly W./M. Sakouta remain leads, not accepted
  variants or occupations. Neither their evidence nor the accepted
  Army intake categories identify new civilian employers.

## Coverage

Saved **30** attempts, added **30** affiliations and revised **4**
existing affiliations. Box dispositions: **8** temporal review,
**6** identity review, **6** archival review, **5** verified employer,
**3** conflicts and **2** earlier documented employer.

The checkpoint preserves **23,978** linked rows and **23,931** active
profiles with documented attempts, inspected sources and archival
assessments. It has **44,392** attempts, **16,279** citations and
**9,498** distinct source documents. Verified named employers remain
**816** (**3.4098%**); verified affiliations rise to **2,183**
(**9.1221%**). **11,635** profiles currently have the requires-archival-review
status. See the [full coverage and claim confidence counts](research_coverage.md).

Repeat import, database integrity and foreign keys, the **200**-profile
audit, and all **21** targeted browser tests passed. The Python suite
ran **1,455** tests; its database-dependent skip passed separately.
The static build preserved all earlier routes and verified all **23,931**
direct profile pages, **10** legacy routes and **26,243** HTML files
with no unresolved internal links. **55,688** external URLs were
inventoried, not all fetched. No unexpected full service identifiers
were found in **26,315** artifacts. The manifest verifies **67** assets
(**200,525,736** bytes), SHA-256:
`cf7ecc73c4a6e61b0e1d2d54c3a96fe107575750ada004a54cadc1124d710944`.

This is a staged research checkpoint. The public Pages release remains
[Batch 1403](release_batch_1403.md).

Replay on a private copy of the Batch 1407 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box672-closeout_batch-1408_2026-12-05.json
```

Next: **Box 673**, **27** filings, printed p. **407**, rows **4–30**.
The first protected-field pass found **3** full-field agreements,
**6** full-field name disagreements, **1** full-field miss and
**1** shorter-field miss; none was imported in this batch. The
[MGH biographical entry for Richard G. Salomon](https://data.mgh.de/databases/mghmit/bin/emp_db_search.xql?id=pnd116767294&v=mgh)
provides dates and named institutional appointments to check against
his existing profile, including Warburg Institute teaching.
