# Batch 1391: Box 655 documentary review

Reviewed all **19** printed filings at `230/86/39/05`: p. **397**,
rows **31–46**, and p. **398**, rows **1–3**. The work preserves
printed values, box assignments, and row-to-person links.

## What the sources support

- **Bruce Rogers.** The [1939 Oregon yearbook](https://scholarsbank.uoregon.edu/server/api/core/bitstreams/9095ba10-0888-4c90-8813-761afc5b77d4/content#page=193)
  lists him as a transfer student from **Pacific College**. Its
  [institutional history](https://digitalcommons.georgefox.edu/heritage_honor/13/)
  identifies the Newberg college, which later became George Fox College,
  distinct from Pacific University. This is earlier attendance, not a
  job or a completed degree. [Charlotte DeForest's account](https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.063_%2326_Dec_23_1966.pdf#page=27)
  identifies earlier Osaka consular service without giving an appointment
  date or title. It describes a later encounter but does not establish
  a separate agency as his immediate predecessor. A typographer and an
  Oregon Bureau of Mines namesake were not substituted.
- **Four exact protected-field matches** give Army intake dates and
  civilian categories. **William G. Roessel's** May 1942 intake predates
  OSS and gives the baker category. Harry Rody's card gives mechanics
  and repairmen; Louis C. Rofrano's gives painters except construction
  and maintenance; Albert S. Rogers's gives a combined chauffeur and
  driver category. Those three Army dates are after OSS was established,
  so the cards alone do not prove their relationship to each person's
  OSS start. No card names a workplace.
- The [1942 Providence directory](https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1942-part-243.htm)
  gives a job and employer to **John J. Roessel**, not William. Nor
  does a [1950 listing](https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1950-part-245.htm)
  make William a documented prewar salesperson. The older Louis Robert
  Rofrano card is not Louis C.'s. The Massachusetts archival [rate
  glossary](https://digitalarchives.sec.state.ma.us/wp-content/uploads/2024/10/Searching_the_Index_of_MA_Casualties_WWII_2024.pdf#page=6)
  supports the naval Chief Storekeeper reading of Richard A. Roe's CSK,
  not a civilian retail job.
- **Delmar M. Roeder.** The exact number still retrieves a different
  name. A separate name search found a matching Delmar M. Roeder card
  whose protected field differs by **one digit**. A [1965 patent](https://patents.google.com/patent/US3186001A/en)
  corroborates the Indiana name only. No number, identity decision or
  pre-OSS job has been substituted.
- A bounded, read-only lookup of **nine** names in the pinned Army
  payload produced **ten** name-only hits and **two** no-hits. Different
  or missing protected fields remain material. Henry F. Rodziewicz's
  matching name has two differing digits; Helmuth H. Roemer's exact-name
  Reserve Corps card has no matching field available; and Charles E.
  Roethe's [Fennimore veteran listing](https://fennimore.com/wp-content/uploads/2015/07/World-War-II-Vet-List-July-2014.pdf#page=4)
  does not connect his candidate card to the OSS filing. The two Alfred
  C. Rogers cards and three Dana Rogers cards remain separate. The
  different José O. Rodriguez card dates from after OSS dissolved.
  None of these name-only results establishes an affiliation.

## Checkpoint and validation

Added **19** documented attempts, **9** public affiliations and claims
(**3 high**, **6 medium**), and **6** private, low-confidence identity
leads. The box now has **8** archival-review, **5** identity-review,
**4** temporal-review, **1** occupation-only, and **1** conflicting
status. The new Army name lookup verifies record width, payload SHA-256
and record count. It returns bounded candidate summaries without
returning full protected identifiers or promoting an identity match.

All **23,978** printed rows remain linked to **23,932** active profiles.
All have a documented attempt, source inspection and archival assessment;
**11,837** remain in archival-review status. The working database now
has **43,977** attempts; **15,921** citations to **9,293** unique source
documents; **811** verified named-employer profiles (**3.3888%**);
and **2,153** verified-affiliation profiles (**8.9963%**). See the
[coverage report](research_coverage.md) for the complete status and
confidence breakdown.

SQLite integrity, foreign keys, repeat import, printed fields and link
preservation, the 200-profile audit and all **19** staged profiles
passed. The Python suite ran **1,401** cases; the one database-dependent
case passed separately on the private checkpoint. The staged release
contains **16,385** public claims. Manifest verification covered
**67** assets (**197,540,935 bytes**), and **69** public artifacts had
no unexpected full service identifiers. Manifest SHA-256:
`9b91b7d7fdbcf15ded75a0cecba3fc2054feb6d9ac34b13313a45eae03aae53b`.

Batch 1391 is staged, not deployed. Live Batch 1389 still reports
**810** verified named employers and **2,150** verified affiliations.

Replay the [evidence bundle](../research/evidence-box655-closeout_batch-1391_2026-12-05.json)
against a private copy of the previous checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box655-closeout_batch-1391_2026-12-05.json
```

Next: **Box 656**, **24** filings on printed p. **398**, rows
**4–26 and 28**. Row 27 belongs to Box 657. Compare the Rogne
filing against the cross-box Sverre B. Rockne alias evidence from
Batch 1389, and keep the two Martin R. Rogers filings separate until
direct evidence resolves the differing rank and protected fields.
