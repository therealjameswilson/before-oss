# Batch 1441: Box 705 documentary review

Visually reviewed **20** printed filings, Edward Shevick through
Jack E Shine, at `230/86/40/05):
[p. 424 rows 32–46](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=424)
and [p. 425 rows 1–5](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=425).
The printed data and row-to-person memberships are unchanged.
Ten existing identity evidence annotations and one link-level
manual review flag were updated.

## Documentary decisions

- **Tamotsu Shibutani.** A [June 1942 letter from Dorothy Swaine
  Thomas](https://digicoll.lib.berkeley.edu/record/171686/files/cubanc6714_b298w01_0045_1.pdf#page=22)
  dates his University of California graduation to May 1942
  and identifies his role in early fieldwork. Shibutani's own
  [August 14](https://digicoll.lib.berkeley.edu/record/171996/files/cubanc6714_b277t01_0848_3.pdf#page=15)
  and [September 12, 1944](https://digicoll.lib.berkeley.edu/record/171996/files/cubanc6714_b277t01_0848_3.pdf#page=18)
  correspondence identifies him as a **research assistant**.
  The documents describe University of California sponsorship
  and research in more than one location. They do not name
  the exact payroll administrator or prove a direct transfer
  from the study into OSS. Retain the study as his last
  documented civilian work before Army service; the Berkeley
  degree is a separate student affiliation.
- **Edward Albert Shils.** His [University of Chicago
  memorial](https://chronicle.uchicago.edu/950202/shils.shtml)
  dates his research assistantship to 1934 and College
  instructorship to 1938. [Raf Vanderstraeten's study citing
  Shils's 1946 CV](https://eprints.lse.ac.uk/117143/1/final_draft_LSE.pdf#page=10)
  places him on leave from 1941–44 while doing wartime
  government work. Preserve Chicago as the last documented
  civilian employer, but do not confuse appointment, leave,
  separation or transfer. [Steven Grosby's introduction to
  Shils's autobiography](https://api.pageplace.de/preview/DT0400.9781351535601_A30394583/preview-9781351535601_A30394583.pdf#page=12)
  identifies earlier social work in New York and then Chicago
  in **1931–32**; neither employer is established. Pennsylvania
  was his undergraduate institution, not his employer.
- **Frederick N. Shilzony.** The [February 1942
  Broadcasting notice](https://www.worldradiohistory.com/Archive-All-BC/FMedia/Broadcasting-Magazine/BC-1942/1942-02-16-BC.pdf#page=46)
  describes RCA communications engineering and a project as
  technical advisor to *Manila Calling*. The latter is now
  classified as a qualified studio affiliation, not proof of
  payroll or of a departure from RCA. The 1938 radio callbook
  supplies his precise initialized name and corroborates the
  technical context; the OSS link remains probable.
- **Army evidence.** **Seven** full-name agreements from **ten**
  exact comparisons; one miss, one middle-element disagreement,
  and one substantively different name. Both padded leads missed.
  Ten filings had bounded literal candidates, none saturated.
  Gerard V Shields's **January 27, 1941** intake predates the
  intelligence agencies; the salesperson category does not name
  a business. John F Shields has a welding grouping and John J
  Shields a civil-engineering grouping. Exact fields distinguish
  their cards; neither grouping identifies an employer. Haldor
  G Shields and Ezra Shine retain separate award-record identity
  evidence. No intake or occupation was attached to the
  conflicted John L Shimondle and Jack E Shine cards.

## Coverage and QA

Added **20** saved reviews, **17** new affiliations, **17** new
claims (**9** high; **8** medium), **24** citations and **8**
distinct documents. Five existing affiliations and ten prior
claims were revised. Re-importing did not increase any counts.
SQLite integrity, foreign keys and the **200-profile** automated
stratified audit passed.

Box 705 dispositions: **6** temporal reviews, **4** identity
reviews, **4** primary archival reviews, **2** conflicts, **2**
verified employers, **1** documented earlier employer and **1**
occupation-only profile. The full checkpoint contains **23,978**
linked rows, **23,930** profiles, **45,222** logged attempts,
**17,034** citations, **9,797** distinct documents and **11,155**
primary archival reviews. Verified named employers cover **825**
profiles (**3.4476%**), and verified affiliations cover **2,247**
(**9.3899%**). Linkage, logged attempts, initial source inspection
and archival assessment cover **100%**. That does not mean the
historical research protocol is complete for everyone.
[Full status and confidence counts](research_coverage.md).

## Site and resume

The staged build under `/before-oss` has **26,301** HTML files:
**26,300** indexed routes plus 404, with no routes lost. All
**23,930** profiles match the **26** public shards; all **11**
legacy redirects and all internal links resolve. The link check
inventoried **55,914** external URLs, not individually fetched.
The release verifier matched **67** assets (**206,395,243** bytes).
The privacy audit found no unexpected matches in **26,373**
artifacts. Manifest SHA-256:
`67f7cdf3a0cb02a199cf177b479c3de26f718b9b9965f397739d9fc6c9194552`.

All **1,580** Python tests and static type checking passed.
All **168** selected desktop, phone and tablet browser checks
passed, including **30** axe accessibility checks.
Batch 1441 is staged, not deployed; verified that the live
[Batch 1438 release](release_batch_1438.md) and
[Oil Companies page](https://therealjameswilson.github.io/before-oss/oil-companies/)
remain available.

Replay on a private copy of the Batch 1440 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box705-closeout_batch-1441_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 706](../research/box706-opening_2026-12-06.md), **30**
filings, including the two separately indexed Herbert B Sholar
filings and Julius Shiskin's academic and government roles.
