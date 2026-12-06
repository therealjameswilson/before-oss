# Batch 1439: Box 703 documentary review

Visually checked **27** filings, Hubert L Shepard through William T
Sheridan, at `230/86/40/05), [p. 423 rows 23–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=423)
and [p. 424 rows 1–3](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=424).
Printed data and person memberships did not change; **13** existing
source-resolution evidence annotations were updated. Preserve
`Cleatus E Sheperd`, `Wetzor O P Sherbowita`, `Bernard T P Sherer`,
and Edith L Sherbine's unexpanded `From Vo`.

## Documentary decisions

- **Whitney Hart Shepardson.** A [1923 Shipping Board staff
  return, printed p. 412](https://www.govinfo.gov/content/pkg/GPO-CRECB-1924-pt1-v65/pdf/GPO-CRECB-1924-pt1-v65-13.pdf#page=2)
  reports appointment as an attorney on **May 2, 1917** and formal
  resignation on **August 15, 1918**. The [1917 travel report](https://www.govinfo.gov/content/pkg/SERIALSET-07583_00_00-022-1390-0000/pdf/SERIALSET-07583_00_00-022-1390-0000.pdf#page=4)
  confirms the contemporary title; the [archival finding aid](https://www.fdrlibrary.org/documents/356632/390886/findingaid_shepardson.pdf/f127a67f-603b-45c9-bfc1-1650f43d157b#page=5)
  summarizes service through July rather than stating the formal
  separation date. The papers separately locate his Vienna work for
  **P. N. Gray and Co.**, the **General Education Board** directorship,
  and [Bates International Bag Co. presidency, 1928–30](https://www.fdrlibrary.org/documents/356632/390886/findingaid_shepardson.pdf/f127a67f-603b-45c9-bfc1-1650f43d157b#page=6).
  The [1938 professional profile](https://www.keyreporter.org/Media/Default/PdfArchives/tkrwinter1938.pdf#page=5)
  documents earlier teaching at **St. Mark's School** and the
  **International Railways of Central America** vice presidency.
  The named employers are not replaced by customers or a parent
  company. Council editorship and treasurer service are separate
  professional affiliations; Colgate, Balliol and Harvard Law School
  are student affiliations. The Roosevelt Library's 1942 embassy role
  and the railroad appointment do not prove the immediate OSS
  predecessor or last civilian employer.
- **Jesse Hauk Shera.** The [contemporary ACRL account, printed p. 77](https://distantreader.org/stacks/journals/crl/crl-10115.pdf#page=2)
  and [federal project's 1943 preface](https://dspace.gipe.ac.in/xmlui/bitstream/handle/10973/35966/GIPE-020490.pdf?isAllowed=y&sequence=3#page=4)
  support the title **Supervisor, Census Library Project** at the
  Library of Congress. The library assignment is his last documented
  civilian government role, not a demonstrated direct transfer to
  formal OSS. The [contemporary account's continuation](https://distantreader.org/stacks/journals/crl/crl-10115.pdf#page=3)
  applies the OSS name to a span starting in 1941. The [NARA agency
  chronology](https://www.archives.gov/research/guide-fed-records/groups/226.html)
  and [Bozzetti and Saldanha's 2017 account](https://dialnet.unirioja.es/descarga/articulo/6038247.pdf#page=5)
  support a **qualified** COI affiliation while personnel orders
  remain unchecked. The existing immediate claim is withheld; the
  Library of Congress civilian assignment stays visible. Sources
  disagree over whether Scripps work continued through 1938 or 1940;
  the date precision records both. His Miami University Library work
  is separate from Scripps employment and from his Miami and Yale
  degrees.
- **Army comparisons.** Ten exact full-name agreements and one
  previously reviewed `Sheperd`/`Shepherd` variant yielded **11**
  intake or Reserve events and separately modeled civilian categories.
  Bernard T P Sherer's Reserve entry is not active-duty reporting;
  Lee L Sherdell's March 1941 intake predates formal OSS. The exact
  field for **Louis W Sherack** still returns an unrelated Army
  name and supplies no prior affiliation for him. The padded Thomas
  Sheridan field missed. None of the occupation or student codes
  names an employer or school.
- **Unresolved candidate:** the prewar academic records for Olgerd P.
  Sherbowitz-Wetzor do not yet link him to the printed Box 703
  split-name filing. No university employer has been assigned to it.

## Coverage

There were **12** eligible exact comparisons and **1** padded
attempt; **18** filings produced bounded literal leads, none
saturated. Added **27** saved reviews, **37** new affiliations and
**37** claims (**1** confirmed, **23** high, **13** medium), **38**
citation rows and **20** distinct documents. Two existing
affiliations and five old claims were revised in place. Re-imports
left totals unchanged. SQLite integrity, foreign keys and the
automated **200-profile** stratified audit passed.

Box 703 dispositions: **10** identity reviews, **10** temporal
reviews, **3** primary archival reviews, **1** conflicting case,
**1** occupation-only profile, **1** documented earlier employer
and **1** verified employer. The full checkpoint contains **23,978**
linked rows, **23,930** profiles, **45,174** logged attempts,
**16,991** citations, **9,781** distinct documents and **11,181**
primary archival-review cases. A verified named employer is recorded
for **825** profiles (**3.4476%**); a verified affiliation for
**2,245** (**9.3815%**). Attempt, initial source inspection, linkage
and archival assessment each cover **100%**; many cases still need
documentary resolution. [Full coverage and confidence counts](research_coverage.md).

## Site and resume

The staged Pages build includes **26,300** HTML files:
**26,299** indexed routes plus 404. No earlier route was lost.
All **23,930** profiles match **26** shards; **11** legacy redirects
and all internal links resolve. **55,900** external URLs were
inventoried, not individually fetched. The verifier matched **67**
assets (**206,070,819** bytes), and the identifier audit found no
unexpected matches in **26,372** artifacts. The manifest SHA-256 is
`90fe47e750ea8ecc66f96722ab9411f694072b7143936780deb10817b7323c4a`.

All **1,572** Python tests and static type checks passed. All **150**
browser checks passed on desktop, phone and tablet, including
**30** axe checks. Batch 1439 is staged, not deployed. The
[Batch 1438 snapshot](release_batch_1438.md) remains live and its
separate GitHub test workflow completed successfully. Temporary
build files from the previous release were cleared after preserving
its manifest and verification reports.

Replay on a private copy of the Batch 1438 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box703-closeout_batch-1439_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 704](../research/box704-opening_2026-12-06.md), **28** filings.
