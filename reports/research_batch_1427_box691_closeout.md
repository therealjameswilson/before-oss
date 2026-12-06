# Batch 1427: Box 691 documentary review

The [NARA index, p. 416 rows 31–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=416)
and [p. 417 rows 1–11](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=417)
were visually checked against four PDF crops. All **27** filings
have location `230/86/40/03` and blank notes. No printed field or
person–row membership changed. The import refined the evidence
assessment on **14** existing links, without deleting claims.

## Documentary decisions

- **Harry Schwartz.** The [Klarman oral history](https://www.nlm.nih.gov/hmd/nichsr/klarman.html)
  documents the candidate's Columbia study and later presence at
  OSS. The candidate remains probable on the **2ND LT** filing.
  The distinct **T 5** filing alone receives the exact-field
  **August 26, 1943** Army intake. Neither education nor the
  broad professional occupation category supplies an employer.
- **Sanford Schwarz.** His [original 1941 acknowledgments](https://dokumen.pub/research-in-international-economics-by-federal-agencies-9780231889650.html)
  document more than two years' association with James T. Shotwell.
  A [1941 review](https://doi.org/10.1086/ahr/46.3.640) records the
  1940 volumes' associate-editor credit. This is qualified earlier
  institutional work, not payroll or the last civilian job.
  The separately filed Sanford **Schwars** remains unmerged.
- **Arthur Sclater.** [The Herald obituary](https://www.heraldscotland.com/news/11956251.arthur-sclater/)
  dates his wood-pulp work to the outbreak of war. The [official
  awards record](https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=154)
  corroborates the British major. No named company is documented in
  the sources actually inspected. A paywalled newspaper lead and
  an encyclopedia derivative were not used to assign a petroleum
  employer, a named wood-pulp firm, or a final civilian employer.
- **Carleton F. Scofield.** The [Yale Psychology register](https://psychology.yale.edu/graduate/history/psychology-dept-phd-graduates)
  documents a 1928 doctorate. That is earlier student status,
  distinct from the University of Buffalo affiliation. A 1947
  publication describing Buffalo leadership does not establish
  when that title began.
- **Army reconciliation.** The exact-field search had **15** eligible
  filings: **11** names agree, **2** returned name-disagreement
  flags and **2** missed. Stanley C. Schwartz's two physical lines
  support **one** February 1943 event. The independent nonshared
  field supports Phillip/Philip Scinto, but Martin V. Schwartz's
  different-name record remains excluded. The bounded searches for
  the two Harry Schwartz filings saturated; no exhaustive name
  count is asserted. Of the codes on **12** accepted intake
  records, **9** have a documented occupational label and **3**
  are not assigned a trade. Code **5-13** is a residual
  miscellaneous-manufacturing category, not **5-12** piano and
  organ tuning. Reserve intake is not an active duty date.

## Coverage and validation

Added **27** attempts, **25** affiliations and **25** claims
(**14** high, **11** medium), supported by **50** claim-source links
and **22** citation records. Box dispositions: **11** temporal review,
**5** identity review, **5** primary archival review, **4** occupation
only, **1** conflict and **1** documented earlier employer. The
versioned bundle imports idempotently. SQLite integrity and
foreign keys passed.

The checkpoint contains **23,978** printed rows, **23,930** active
profiles, **44,861** attempts, **16,702** citations and **9,648**
distinct documents. Index linkage, documented attempt, documented
source inspection and archival assessment are **100%**; these are
not verified-employer coverage. **821** profiles have verified
named employers (**3.4308%**); **2,222** have verified affiliations
(**9.2854%**). **11,387** have primary archival-review status. See
[confidence and disposition counts](research_coverage.md).

The staged site has **26,273** HTML files in the link audit,
**26,272** directory-index routes (plus the stand-alone 404 page),
**23,930** direct profiles in **26** shards and **11** legacy
redirects. No existing directory-index route was lost. Internal
links resolve; **55,798** external URLs were inventoried, not all
fetched. All **67** manifest assets matched (**203,765,076** bytes).
The public identifier audit found zero unexpected matches across
**26,345** artifacts. Manifest SHA-256:
`f504d4f3390208aa3a346614a221612ed4c40ec84a8de1ab0a211d9b8c2d2d81`.

The Python suite ran **1,528** tests with one checkpoint-dependent
skip; the corresponding **4** tests passed separately with the
populated checkpoint. Type checks and the automated 200-profile
audit passed. The staged site passed **12** targeted profile checks,
**33** core browser checks, **6** analysis checks and **30** axe
checks across desktop, phone and tablet. An initial run used
the wrong date presentation in its assertion, and a concurrent
run hit the scratch-space limit; the sequential rerun passed.
The active [Batch 1424 deployment](release_batch_1424.md)
is unchanged; its manifest and the live Oil Companies route were
rechecked over HTTPS.

Replay on a private copy of the Batch 1426 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box691-closeout_batch-1427_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 692](../research/box692-opening_2026-12-06.md), **34** filings.
