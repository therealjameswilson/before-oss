# Batch 1405: Box 669 documentary review

Checked all **27** Box 669 filings at `230/86/39/07` against the rendered
[index page](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=405),
rows **1–27**. There are no row notes in this box. Theodore Ryan (row 27)
remains distinct from Theodore S. Ryan (CAF-2, row 28, Box 670).

## Findings

- **Ellis Wilson Ryan.** The [1950 fraternity profile](https://www.phikappapsi.com/wp-content/uploads/2019/06/1949-50_vol70_no1-4.pdf#page=92)
  describes Shaw High, Irving School and Ohio State attendance. It
  separates his insurance work and Cleveland Arena directorship from
  his later Toledo Ice House venture. The [fraternity memorial](https://phikappapsiarchive.com/wp-content/uploads/2012/03/1966-67_vol87_no1-4.pdf#page=68)
  adds two qualified early jobs: General Electric and deckhand on an
  unnamed lake freighter. The Ice House was his latest documented
  civilian venture before the June 1942 Army Air Corps commission,
  not necessarily an ownership or payroll end date. The later OSS
  selection followed his Randolph Field posting.
- **Joseph Michael Francis Ryan Jr.** The [obituary](https://www.washingtonpost.com/archive/local/2002/08/02/joseph-ryan-jr/81751ceb-ca23-4a29-97aa-d7e305446e2d/)
  dates the UCLA physics and meteorology certificate to **1943**, not
  the Army Air Forces posting or the OSS detail. It gives two wartime
  specialties without establishing which duty immediately preceded
  the detail, and does not establish whether the certificate preceded it.
- **Winthrop Rutherford.** The [Marine roster](https://www.ibiblio.org/hyperwar/USMC/USMC-OSS/USMC-OSS-Reprise.html)
  adds the spelling **Winthrop Rutherfurd Jr.** to the index spelling
  and supports the Marine captain designation. The precise name and
  suffix match the [1936 double-sculls report](https://digital.la84.org/digital/api/collection/p17103coll6/id/5751/download#page=1).
  The rowing association is a qualified affiliation, not a job or
  evidence of Olympic team selection. No prewar Coast Metals role
  is inferred from later references. John P. Rutherford's Navy Reserve
  filing is kept separate from the unconfirmed Princeton namesake.
- **Louis Ruzich.** The Army field returns **Louie**, not **Louis**.
  The difference is visible without discarding the corroborated OSS
  identity. The [local account](https://jcity.center/wp-content/uploads/2025/10/2511JCAN-BS-final-corrected.pdf#page=7)
  and the [family recollection](https://www.west-point.org/family/awon/star/issue59.PDF#page=5)
  share a family source. Only the former gives the Corps of Engineers
  chronology. Neither gives a posting start date or a named prior
  employer. The Army card's civilian code is not published for him.
- **Army comparisons.** Four of seven exact fields agree, one returns
  the Ruzich spelling difference, and two miss. Both comparison-only
  shorter fields miss. The agreeing cards identify dated Army intake
  for William J. Rust, David Rutzisky, Andrew J. Ryan and Joseph A.
  Ryan. Their categories are machine-shop work, waiting service,
  stock clerk, and stenographer/typist respectively, not employers.
  James J. Ryan's separate literal-name search saturated; it is not
  counted as a miss. Rutzisky's February 1942 Army record predates
  OSS; the other three cards do not establish the transfer sequence.

## Coverage

Saved **27** source-review attempts: **14** identity review,
**5** temporal review, **7** archival review and **1** verified-employer
status. Added **15** affiliations and revised **6** in place. The three
withheld identity leads and one evidence discrepancy are not employer
claims. Printed fields and source-to-person links are unchanged. Only
the derived entity-resolution evidence field changed on eight rows.

The staged checkpoint preserves **23,978** linked rows and **23,931**
active profiles, all with documented attempts, inspected sources and
an archival assessment. There are **44,324** attempts, **16,214**
citations, and **9,457** distinct cited documents. Verified named
employers: **816** (**3.4098%**); verified affiliations: **2,181**
(**9.1137%**). **11,667** profiles have the requires-archival-review
status. See [all coverage, status and confidence counts](research_coverage.md).

Repeat imports, SQLite integrity and foreign keys, and the automated
**200**-profile audit passed. The Python suite ran **1,455** tests;
its source-database skip passed separately. All **24** targeted
Playwright checks passed across desktop, phone and tablet.

The staged static build rendered **26,221** routes, preserved every
route from Batch 1404, and matched **23,931** direct profiles and
**10** legacy routes. All internal links resolved; **55,643** unique
external URLs were inventoried, not all fetched. The identifier audit
found **0** unexpected matches in **26,293** files. The local
manifest verifies **67** assets (**199,902,146** bytes), SHA-256:
`7a64a427558df88c86f987d9596384ac7afcabd3e8887c0847d4d93d3d7df286`.

The [Batch 1403 public release](release_batch_1403.md) is unchanged.
Box 669 is a staged research checkpoint, not a new Pages deployment.

Replay onto a private copy of the Batch 1404 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box669-closeout_batch-1405_2026-12-05.json
```

Next: **Box 670**, **14** filings on printed p. **405**, rows **28–41**.
The first Army check found **4** exact agreements, **3** exact-field
name differences and **3** exact misses. The two shorter fields
yielded **1** name difference and **1** miss. No Box 670 research
outcome was imported.
