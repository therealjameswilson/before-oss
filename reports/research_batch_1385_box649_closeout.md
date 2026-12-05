# Batch 1385: Box 649 documentary review

Reviewed all **36** printed Box 649 filings at **230/86/39/04**,
printed p. **394**, rows **10–45**. The page image confirms the
literal `Record` and `French` notes, `Authur` spelling, and Edgar S.
Robbins's `CPC-3` grade. `H B Robert` (row 29) and `H B Roberts`
(row 46, Box 650) remain separate; initials and grade alone do
not prove that these are duplicate filings.

## Findings and limits

- **Glaucia B. Roberts.** [Gunnar Myrdal's 1944 preface, p. xi](https://runeberg.org/adilemma/0013.html)
  identifies a Glaucia B. Roberts among the assistants on the study.
  The [Schomburg finding aid](https://archives.nypl.org/scm/20555)
  supplies institutional context for the Carnegie-sponsored research.
  The distinctive exact name makes the OSS identity probable, but
  no signed paperwork bridges the records. The dated research phase
  does not establish her individual tenure, wages, payer, or immediate
  pre-OSS role. The projection includes a qualified research affiliation,
  not employment by the sponsor.
- **Five Army intake observations.** Exact protected-field and name
  matches corroborate wartime intake for James R. Roach, Woodrow W.
  Robarge, Hilton W. Robbins, Felix W. Robbio, and Eston J. Roberts.
  Army classifications record railroad clerks, a broad semiprofessional
  category, foremen, welders and flame cutters, and the combined barber,
  beautician and manicurist category, respectively. They do not name
  civilian employers or establish the order of Army intake and first
  OSS duty. James Roaden's December 1945 and Joseph M. Roberto's June
  1946 observations are post-OSS and support identity only.
- **Three candidates withheld.** The [Lexington 1940 directory](https://cdm17538.contentdm.oclc.org/digital/api/collection/p17538coll13/id/864/download#page=1)
  records a Chester F. Robards as a University of Kentucky student,
  not an employee. The [1949 NACA technical note](https://ntrs.nasa.gov/api/citations/19930082589/downloads/19930082589.pdf?attachment=true#page=1)
  does not connect the student or the author to the indexed lieutenant.
  [Baldwin's 1937 directory](https://upload.wikimedia.org/wikipedia/commons/8/8f/Baldwin%27s_Washington%2C_North_Carolina_City_Directory_%281937%29_-_DPLA_-_607bcb0f78b336335492d59f43a8480c.pdf#page=158)
  identifies an Edgar S. Robbins as vice president of E. P. Rhodes Inc.,
  a Gulf Oil products distributor, not as a Gulf Oil employee. A
  [federal payroll](https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt4/pdf/GPO-CRECB-1941-pt4-13-1.pdf#page=15)
  names Edythe **C.** Roberts at the Office of Government Reports, but
  no independent source establishes the middle initial or the OSS match.
  None of the three is attributed publicly to the person in the index.

## Coverage and checks

Added **36** reviewed attempts, **14** medium-confidence claims
(**11** qualified public and **3** held), and **17** citation records
to **11** additional distinct documents. Box outcomes: **25**
archival-review, **7** temporal-review, **3** identity-review, and
**1** occupation-only. No named employer was verified in this box.

All **23,978** printed rows remain linked to **23,932** active
profiles. Every active profile has a documented attempt, source
inspection, and archival assessment; **43,835** attempts are logged.
**811** profiles have a verified named employer (**3.3888%**) and
**2,139** have a verified affiliation (**8.9378%**). **11,891**
remain in archival-review status. The checkpoint contains **15,802**
citations to **9,217** distinct documents. See the
[coverage report](research_coverage.md) for all confidence and status
counts. Source inspection is not completion of historical research.

SQLite integrity, foreign keys, repeat import, exact extraction and
link preservation, and the seven checks in the 200-profile audit
passed. **1,367** Python cases passed, including one checkpoint-only
case run separately, and **11** staged profiles passed targeted
projection checks. The local snapshot has **16,298** public claims.
Its manifest verified **67** assets (**196,702,666 bytes**); no
unexpected full service identifiers were found across **69** scanned
artifacts. Manifest SHA-256:
`6c5d4364741113fe7f817f2a09db2686816880823f7e08038cac8250f4300116`.
This was a staged data snapshot, not a site deployment. Live Batch
1382 still reports **811** verified-employer profiles, **2,137**
verified-affiliation profiles and **16,267** public claims.

To replay the [reviewed bundle](../research/evidence-box649-closeout_batch-1385_2026-12-05.json)
against a private copy of the preceding SQLite checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box649-closeout_batch-1385_2026-12-05.json
```

Next: Box **650**, **28** filings on printed p. **394** row **46**
and p. **395** rows **1–27**.
