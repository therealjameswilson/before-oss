# Batch 1362: Box 626 documentary review

Reviewed **23** filings at **230/86/39/01**: printed p. **380**, rows
**31–46**, and p. **381**, rows **1–7**. Checked the name/rank and
box/notes columns against the rendered source pages. The notes
`Also Ra` and `Also 335` and the unfamiliar `CSPP` grade remain
literal. All printed fields, person mappings and manual-review flags
were preserved.

## Findings

- **Edwin J. Putzell Jr.** The [Library of Congress interview
  collection](https://www.loc.gov/item/afc2001001.08441/) records his
  clerkship before law-school graduation, and [Harvard Law School](https://hls.harvard.edu/today/in-memoriam-summer-2004-bulletin/)
  dates firm entry to **1937** and identifies the class of 1938.
  A [1937 Dartmouth class note](https://archive.dartmouthalumnimagazine.com/article/1937/2/1/class-of-1925)
  verifies the historical Donovan, Leisure, Newton and Lumbard firm
  name, not Putzell’s dates. The clerkship remains his last documented
  private employment before wartime government assignment; its
  unsupported 1942 end date and immediate-OSS flag were removed.
  The [National Park Service](https://www.nps.gov/articles/wild-bill-donovan-and-the-origins-of-the-oss.htm)
  identifies him in the COI/OSS secretariat, citing his April 1997
  interview (RG 263, Box 3, pp. 39–40). Lawrence C. Soley’s
  [archival study](https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf#page=77)
  independently includes him in COI. The office is recorded as the
  **probable immediate organizational affiliation**, not as an
  established transfer date. The Library of Congress gives the year
  1942 for Navy/OSS service, not individual appointment dates or a
  separate intervening Navy posting. Harvard Law School is recorded
  as education, not an employer. **Edward J. Putzell** remains a
  separate filing and receives none of Edwin’s roles.
- **Ted S. Pytlinski and Andrew B. Puskas.** The exact
  [Army file](https://catalog.archives.gov/id/1263923) records Pytlinski’s
  **20 June 1941** entry and a broad metal-finishing category. The
  card linked to Andrew B. Puskas records **3 March 1944** entry and
  a semiprofessional occupational group. A second same-name Puskas
  card has a different protected reference and is not used to infer
  earlier entry. Andrew V. Puskas remains distinct. Neither exact
  match names an employer or shows an immediate transfer.
- **Unattributed leads.** The earlier American **Stuart O. Pusey**
  in the Yale directory and Lansdowne WWI history is a useful
  candidate, but neither record supplies an independent bridge to
  the OSS officer documented in Operation Airedale. The short-field
  Army lead for **Harold P. Pyle** disagrees on the middle initial.
  Neither candidate’s dates, work or education are published as
  belonging to the filed person. The [French National Assembly biography
  of Louis Puy](https://www2.assemblee-nationale.fr/sycomore/fiche/6541)
  likewise does not connect the physician to the indexed lieutenant.

## Checkpoint and QA

Added **23** research attempts, **6** affiliations and **8** claims
(**2 high**, **4 qualified medium**, **2 withheld low-confidence
identity leads**). Revised the existing Putzell law-firm affiliation
and two claims in place, retiring the immediate-law-firm inference.
There are **24** additional claim-to-source links and **10** additional
distinct source documents. Batch dispositions: **18** archival review,
**2** identity review, **2** temporal review, and **1** retained
verified employer. The staged snapshot contains **15,904** public claims.

Index linkage remains **23,978 / 23,978**. All **23,932** active profiles
have a logged attempt, a documented source inspection and an archival
assessment. **805** have a verified employer (**3.3637%**); **2,097**
have a verified affiliation (**8.7623%**); **12,066** remain in
archival-review status. There are **15,266** citations and **8,939**
distinct source documents. See the [coverage report](research_coverage.md)
for the full breakdown. Attempt coverage is not completed research coverage.

Integrity, foreign keys, protected-identifier checks and idempotent
re-import passed. All seven checks in the [200-profile audit](profile_audit.md)
passed. The clean checkout passed **1,253** tests; the skipped private
source fixture passed separately against the reviewed checkpoint.
Six affected public projections were checked directly. The staged
manifest verified **67** assets (**193,019,911 bytes**; SHA-256
`a0056fdba3f15368e7880b7563f2439b3b26598d97abe8617a39a74a64de93f7`).
No unexpected service identifiers were detected in **69** staged public
artifacts. The live site is still the [Batch 1360 release](release_batch_1360.md).

Resume with the closed private `batch1362-box626-recheck.sqlite`
checkpoint or replay the reviewed bundle into a private copy of Box 625:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box626-closeout_batch-1362_2026-12-05.json
```

Next: **Box 627**, **21** filings on printed p. **381**, rows **8–18**
and **20–29**. Row **19** is a separate Box **628** filing.
