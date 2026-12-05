# Batch 1376: Box 640 documentary review

Reviewed **42** printed filings linked to **42** profiles at **230/86/39/03**:
p. **388**, rows **35–46**, and p. **389**, rows **1–30**. Page images
confirm that Carlo Resio's `Capt` appears in the middle-initial
column. His documented Italian Navy assignment is separate from
that raw cell; the cell was not repaired or interpreted as a U.S.
commission. `photogra`, `Extract fr`, `French`, `fingerpri` and
`British A` remain as printed.

## Findings

- **Robert T. Reppenhagen** describes working as an inspector and
  then a riveter at **Curtiss Aircraft** before Marine service in his
  [state military museum interview, pp. 1 and 7–8](https://museum.dmna.ny.gov/application/files/1915/9464/6045/Reppenhagen_Robert.pdf#page=7).
  A [federal decision on a 1942 contract](https://www.gao.gov/products/b-58371)
  corroborates the company's period name: **Curtiss-Wright
  Corporation, Airplane Division, Buffalo Plants**. The interview
  does not fix his exact plant or payroll dates. It separately
  identifies **Drew Field** as his immediate Army posting before OSS
  recruitment, following previous Marine officer training and Army
  intake. His Army card's broad education-related occupation code
  does not establish earlier teaching; the interview dates his
  school-teaching job to after the war.
- **Anker Rentse** became **Irrigation Officer** for the **Kelantan
  Government** in **1933**. The [Danish geographical society memorial](https://tidsskrift.dk/geografisktidsskrift/article/download/48467/61387/107155#page=1)
  and [Auckland Museum](https://www.aucklandmuseum.com/collection/object/1160285)
  distinguish that appointment from his early travel and plantation
  work. The memorial names earlier work for the **Danish Ministry
  of Agriculture** and on an **East Asiatic Company** plantation.
  The [National Museum's 1932 report](https://tidsskrift.dk/geografisktidsskrift/article/download/47956/60364?inline=1)
  identifies plantation management but does not name an employer for
  that particular role. The [Archipel introduction](https://revue-archipel.fr/pdfnumeros/HORS_SERIE_2%282022%29.pdf#page=27)
  dates his first arrival to 1924; that does not fit the memorial's
  account of Malaya work before Danish employment in 1922–1927.
  The earlier company's dates remain open. British Army service is
  distinct from the last civilian position and has no verified first
  OSS transfer date.
- **George S. Rentz** is now linked with high confidence to the
  documented Cairo OSS representative. [William Facey's introduction](https://www.academia.edu/42015471/George_Rentz_and_the_Birth_of_Wahhabism_in_Saudi_Arabia)
  places the **Coordinator of Information** immediately before OSS
  (qualified; first appointment orders not located). A [Library of
  Congress oral history](https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004sto05/2004sto05.pdf#page=2)
  supports the attribution to the **North Syria School for Boys**,
  but recalls a year of teaching, not the full three years of
  residence reported by Facey. [Berkeley](https://melc.berkeley.edu/about/history-melc)
  independently documents his master's studies. The later Aramco
  job is **not** entered as a pre-OSS oil-company role.
- **Vorley M. Rexroad.** A [signed 1937 article](https://www.glenville.edu/sites/default/files/assets/mercury_19370112.pdf#page=1)
  corroborates his student reporting at **Glenville State Teachers
  College**. It does not establish paid newspaper employment.
  The [college's 1993 profile](https://www.glenville.edu/sites/default/files/assets/mercury_19930407.pdf#page=5)
  documents earlier summer timber work without naming a company.
  The existing qualified Cowen High School claim remains separate.
- **Alfred D. Reutershan.** State publications document a scheduled
  [1926 inspection detail](https://museum.dmna.ny.gov/application/files/5415/7971/0489/NYNG1925_12.pdf#page=8),
  temporary [1933 Guard duty](https://museum.dmna.ny.gov/application/files/9115/7971/7277/NYNG1933_10.pdf#page=5),
  and attendance at a [1939 staff course](https://museum.dmna.ny.gov/application/files/4916/1141/3419/AG_Report_1939.pdf#page=62).
  None names his civilian employer.
- **Army comparisons:** eight exact-name and one given-name/surname
  alignment, with two Reserve cards kept separate from activation.
  Two exact-field results name different people and are not assigned
  to the indexed profiles; one of those cards also dates to 1946.
  Nine additional comparisons returned no Army card, including
  one shared field and two padded diagnostic leads.

## Checkpoint and verification

Added **42** reviewed attempts and **32** new affiliations and claims;
amended one existing affiliation and claim in place. Net changes:
**72** claim-to-source links, **38** citations to **22** additional
distinct documents, and **7** organizations. Box dispositions:
**27** archival review, **8** temporal review, **3** conflicts,
**2** documented earlier employer, **2** verified employer.

**23,978 / 23,978** source rows remain linked to **23,932** active
profiles, all with a documented attempt, source inspection and
archival assessment. **43,591** attempts are logged. **809 / 23,932**
profiles have a verified employer (**3.3804%**) and **2,127 / 23,932**
have a verified affiliation (**8.8877%**). **11,940** profiles have
archival-review status. The database holds **15,579** citations to
**9,089** distinct documents. See the [coverage report](research_coverage.md)
for all dispositions and confidence counts.

SQLite integrity, foreign keys, unchanged printed fields and link
membership, and repeat import passed. The only source-row link-status
change came from George S. Rentz's documented identification. The
200-profile audit passed all seven checks, and six staged profiles
passed direct content tests. Python discovery ran **1,322** tests,
with one database fixture skipped there and passed separately.
The staged public projection contains **16,168** claims and **67**
verified assets totaling **195,438,004 bytes**. No unexpected full
service identifiers appeared in **69** scanned artifacts. Staged
manifest SHA-256:
`8720947a65eab95ad13c154f18aab9f4935604bab4994ae07309f87c82333cb4`.
Batch 1376 was staged, not deployed.

Replay the [reviewed bundle](../research/evidence-box640-closeout_batch-1376_2026-12-05.json)
against a private copy of the preceding checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box640-closeout_batch-1376_2026-12-05.json
```

Next: **Box 641**, **31** filings at the same location, printed
p. **389**, rows **31–46**, and p. **390**, rows **1–15**.
