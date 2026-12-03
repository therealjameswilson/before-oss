# Batch 1310 — Box 574

Reviewed December 3, 2026. The box contains **26** printed entries,
20 on [page 350](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=350)
and six on [page 351](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=351),
at **230/86/37/07**. The original names, grades, and routing were
visually checked; all **5** cases with only one nonplanned log for
a negative disposition were included.

## Findings and limits

- **Charles Kendall O’Neill** worked on the relief program in
  El Oro, Ecuador, before his OSS service.
  [Dartmouth’s biographical entry](https://archives-manuscripts.dartmouth.edu/agents/people/2064)
  and [his papers, MS-494](https://archives-manuscripts.dartmouth.edu/repositories/2/resources/2894)
  tie him to the inter-American program. The
  [1947 federal administrative history](https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523/html/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523.htm)
  identifies its historical administering institution as the
  **Institute of Inter-American Affairs**, under the Office of the
  Coordinator of Inter-American Affairs. That is a government
  assignment; individual payroll terms, title, and accession
  dates are not established. The printed **Oneil** and Army
  **Oneill** spellings are preserved as distinct readings. A family
  account’s exact title and enlistment timing remain unverified.
- **Arthur Heath Onthank** authored a
  [1917 research publication](https://www.loc.gov/item/17028197/)
  issued by the **National Shawmut Bank** in Boston. The claim
  records a publishing and research affiliation, not bank payroll
  employment or work in a tannery. His documented civilian War
  Department position remains separate. A
  [dated 1942 committee reference](https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm)
  does not establish the immediate route into OSS.
- Five exact nonshared Army matches add information without
  naming employers. **Thomas Oneal** (March 27, 1944) is coded
  for stenography/typing, **Ray B. Oneill** (October 29, 1942) for
  student status, **Robert G. Oneill** (May 20, 1943) for
  managers and officials not elsewhere classified, **Jo K. Ong**
  (August 5, 1942) for wholesale management, and **Paul J. Onofer**
  (December 2, 1942) for electroplating, galvanizing and related work.
  Ong’s record is a **reserve entry**, not proof of activation.
  None establishes a school, company, exact duties or individual OSS
  accession date. [Army records](https://catalog.archives.gov/id/1263923);
  codebook [171](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=171),
  [173](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=173),
  and [304](https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf#page=304).
- **Cornelia Rockwell O’Neill** still has two documented student
  affiliations. The exchange-program lead comes from a family
  narrative and has not been corroborated by an employment or
  assignment record. In particular, the institute named for her
  cannot be equated with Charles’s institute on the basis of a
  similar name or marriage. **Dermot M. O’Neill’s** earlier
  qualified assignments stay published as probable, not verified
  links to this OSS filing.
- The **Alan L. Oneill** Army reference conflict remains unresolved.
  The single- and double-L **William F. Oneil / Oneill** filings
  remain separate. For **Etienne Oostendorp**, the legacy
  Reading Room URL now redirects; the previously reviewed 1945
  letter is traceable by **CIA-RDP13X00001R000100020008-4**.
  A later institutional mention supplies neither his previous
  employer nor the timing of an assignment. It was not used to
  import someone else’s role.

## Coverage and replay

| Measure | Working database |
| --- | ---: |
| Printed index rows linked | 23,978 / 23,978 |
| Active profiles with source inspection and archival assessment | 23,933 / 23,933 |
| Original personnel files logged as reviewed | 8 |
| Profiles with verified employment or self-employment | 795 (3.3218%) |
| Profiles with a verified affiliation | 2,013 (8.4110%) |
| Profiles in requires-archival-review status | 12,541 |
| Negative-protocol dispositions | 398 |
| Negative dispositions with one nonplanned log | 32 |
| Known commissioned in that single-log subset | 0 |
| Citation records / unique source documents | 14,077 / 8,519 |

The two high-confidence findings add detail to already-counted
profiles, so the verified-person headcounts remain unchanged.
The [coverage report](research_coverage.json) gives full claim
confidence and research-status distributions. A source inspection
does not mean that a pre-OSS history has been completed. Next in
the single-log recheck queue: **Box 575, page 351, row 9**.

Use a writable copy of the Batch 1309 checkpoint:

```sh
python3 -m oss_research --db "$CHECKPOINT" import-reviewed-evidence \
  research/evidence-box574-recheck_batch-1310_2026-12-03.json
python3 -m scripts.audit_protocol_dispositions --database "$CHECKPOINT" \
  --single-attempt --limit 25
```

The repeated import produced one set of **26** attempt logs,
**12** claims and affiliations (two high, ten medium), **30**
claim-source links, **25** citation records for **10** newly
represented documents, and two new organizations. No original OSS
jacket was opened and no website deployment was made.

SQLite integrity, foreign keys, organization lineage, immutable source
fields, person links, and page QA passed. None of the 14 scoped
protected references appeared in the checked artifacts. All seven
checks across the 200-profile audit and all **1,004** Python tests
passed. Gender was not inferred from index names.
