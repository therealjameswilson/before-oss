# Batch 1420: Box 684 documentary review

Reviewed **31** printed Box 684 filings at `230/86/40/02`:
[p. 412](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=412)
rows **43–46** and
[p. 413](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=413)
rows **1–27**. The cropped visual check confirmed the abbreviated
notes `ASN is n` (Schmahl) and `Consulta` (Erich F. Schmidt).
They remain unexpanded. No printed source field or source-to-person
membership changed.

## Documentary decisions

- **Bernadotte E. Schmitt.** The
  [Chicago papers guide](https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.SCHMITT)
  describes temporary teaching in 1924. The
  [Library of Congress guide](https://findingaids.loc.gov/repositories/19/resources/5473)
  dates the regular professorship from 1925, the named chair from
  1939, and OSS work from 1943 to 1945. His Chicago appointment
  ended in 1946. This verifies an earlier employer with an overlapping
  appointment, not the last paid work or the immediate transfer to OSS.
  The earlier claim about his last civilian employer is superseded.
  The two guides and the
  [American Historical Association memorial](https://www.historians.org/person/bernadotte-e-schmitt/)
  separately support teaching at Western Reserve University,
  World War I Army service, and journal editing from 1929 to 1946.
  The journal role is an editorial affiliation, not evidence of
  a separate payroll employer.
- **Horace W. Schmahl.** A
  [published archival study](https://www.tandfonline.com/doi/full/10.1080/02684527.2026.2627196)
  cites a 1941 Army Military Intelligence reference to his German
  translation work. This is a qualified earlier government affiliation,
  not proof of enlistment or employment terms. The previously sourced
  Justice Department contract is separately preserved. The
  [NYU Lowenthal Papers](https://findingaids.library.nyu.edu/tamwag/tam_190/all/)
  provide a physical follow-up, not evidence of a new job. The
  Michigan archive returned 403 during this review, so its prior
  citation retains the prior inspection date. The unrelated work
  documented after the war and the unnumbered Army lead are not used
  to fill his earlier history.
- **Reeve Schley Jr. and William H. Schmagel.**
  [Schley's family notice](https://www.legacy.com/us/obituaries/nytimes/name/john-schley-obituary?id=57954716)
  places him at Fort Riley early in the war, without an exact year or
  rank there. The dated [director's office listing](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf)
  documents OSS association by February 1944, not immediate transfer
  from Fort Riley. His father's [banking and legal career](https://jerseyhistory.org/manuscript-group-787-reeve-schley-sr-1881-1969-banker-lawyer-autograph-collection-1670-1969/)
  belongs to a different person. Schmagel's previous qualified
  Signal Corps-to-Air Corps-to-OSS sequence is preserved. No exact
  dates or civilian employer were added from the missed Army field.
- **Adolph W. Schmidt.** The
  [biographical entry](https://www.reaganlibrary.gov/public/digitallibrary/smof/dcos/deaver/box-012/40-137-7065105-012-019-2016.pdf#page=26)
  still supports Mellon National Bank as his last documented
  civilian employer before 1942 Army service. His
  [Princeton class memorial](https://www.princeton.edu/~paw/archive_new/PAW00-01/12-0321/memorials.html)
  corroborates Harvard business study ending in 1929, not a Harvard
  job. The memorial's erroneous war designation is not used to date
  his Army service. The immediate military transfer is still unknown.
- **Protected Army comparison.** Checked **17** exact fields and
  **two** shorter lead-only fields. Twelve exact comparisons
  returned cards; **11** are attributable. The Schlickenmaie filing
  has a nonshared full-field bridge to the initialized
  **H. W. Schlickenmaier** form. Joseph L. Schmid's card adds
  **Jr.** and Jack C. Schmidt's omits the middle initial.
  Frederick C. Schlien's card is materially different and stays
  unassigned, separate from the Schlein filing in Box 683.
  Alexander P. Schmalz's reserve entry records no activation date.
  **Eight** decoded civilian categories do not identify employers.
  Two and sixteen literal leads respectively do not bridge Robert C.
  Schmid and Robert C. Schmidt, who remain separate filings.

## Coverage and validation

Added **31** research attempts, **24** affiliations, **24** claims,
**26** citation records and **one** review decision. Revised
two existing affiliations and two associated claims. The box has
**5** primary archival, **9** identity and **11** temporal review
statuses; **3** occupation-only outcomes; **1** conflict;
**1** documented earlier employer and **1** verified-employer status.

All **23,978** printed rows link to **23,930** active profiles.
All active profiles have a documented attempt, source inspection
and archival assessment. The checkpoint holds **44,692** attempts,
**16,538** citations and **9,598** distinct source documents.
Verified coverage is **819** named employers (**3.4225%**) and
**2,208** affiliations (**9.2269%**). **11,492** profiles have primary
archival-review status. [Exact status and confidence totals](research_coverage.md)
are generated from SQLite. These counts do not mean all personnel
have a finished prehistory or that all physical files were examined.

SQLite integrity, foreign keys and the 200-profile automated audit
passed. Replaying both imports retained one review decision, one
attempt per reviewed filing and the intended supersession. No
source-to-profile membership changed.

The staged `/before-oss` build produced **26,262** HTML routes
with none lost: **23,930** direct profiles in **26** shards,
**11** former profile redirects, and a new journal organization
page. All internal links resolve. **55,758** external links were
inventoried, not all fetched. **67** manifest assets verified
(**202,608,392** bytes); SHA-256:
`1c5bc669133d187397a2e8974da717126b90960da301fcb09aca070cfc8a6fae`.
The protected-identifier audit found no unexpected matches in
**26,334** public artifacts.
The live site is still [Batch 1417](release_batch_1417.md).

The Python suite ran **1,497** tests with one checkpoint-dependent
skip; that test passed separately on the populated checkpoint.
All **78** staged browser tests passed across desktop, phone and
tablet: **9** Box 684, **33** core, **6** analysis and **30** axe
accessibility checks.

Replay on a private copy of the Batch 1419 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box684-closeout_batch-1420_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-review-decisions \
  research/box684-review-decisions_batch-1420_2026-12-06.csv
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 685](../research/box685-opening_2026-12-06.md),
**18** filings on p. 413 rows **28–45**.
