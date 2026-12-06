# Batch 1451: Box 715 documentary review

Reviewed **23** filings in [printed p. 430, rows 5–27](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=430),
location `230/86/40/07`. Notes are blank; the printed grades
are `T/5` on Angelo Sirico and `PFC` on Anthony Sirtaut.
All raw and normalized fields and row-to-person links are
unchanged. The two Martin Singer filings remain separate.

## Documentary decisions

- **Curt Siodmak:** The [German Film Institute](https://www.filmportal.de/person/kurt-siodmak_daeeac741bda452fb9ba2786e2da1ab3)
  documents temporary employment at British International
  Studios, Elstree, in 1933. Treat the Gaumont-British writing
  commission and [Universal](https://catalog.afi.com/Film/27080-THE-WOLF-MAN)
  and [RKO](https://catalog.afi.com/Film/510-I-WALKED-WITH-A-ZOMBIE)
  screen credits as professional affiliations, not proof of
  payroll employment. The RKO production date is 1942; release
  in 1943 does not date the end of the engagement. The immediate
  predecessor and last civilian employer remain open.
- **John K Singlaub:** The [Army memorial history](https://arsof-history.org/pdf/v19n1_2022_roundup.pdf#page=102)
  dates his departure from UCLA and commission in the Army
  Reserve to 1943. His [2012 interview](https://www.defensemedianetwork.com/stories/interview-with-maj-gen-john-k-singlaub-u-s-army-ret/)
  identifies the 515th Parachute Infantry Regiment as his
  posting when OSS recruited; [Army history](https://arsof-history.org/icons/singlaub.html)
  dates recruitment to November 1943. The original transfer
  orders were not inspected. UCLA is education, not employment.
- **Charles Siragusa:** The [Illinois commission's 1982 annual
  report](https://www.ojp.gov/pdffiles1/Digitization/89442NCJRS.pdf#page=17),
  published in March 1983, documents INS employment in
  1935–39 and a 1939 transfer to the Federal Bureau of
  Narcotics. The Bureau remains his last documented civilian
  employer, but the [March 1944 OSS assignment](https://www.archives.gov/files/research/mlk/releases/2025/0721/00404988_house_select_committee_on_104-10062-10101.pdf#page=3)
  does not itself date a bureau detachment or Navy commission.
  The database no longer presents a direct bureau-to-OSS
  transfer. NYU education is qualified, not an employer.
- **Army comparisons:** Ten exact nonshared fields returned
  nine name agreements and one single-letter disagreement.
  The one comparison-only padded field missed. Twelve filings
  had one or more literal-name hits. Preserve both forms of
  Aristole/Aristotle J Sioris without naming a brokerage.
  The 1942 Sippola event is reserve entry, not active posting.
  Five Army manual images were visually inspected. Ten dated
  Army events and nine civilian code groupings are kept
  separate; Sirico's residual grouping was not published as
  an occupation. Loren A Singer's student grouping identifies
  no school; the [obituary](https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=74)
  puts Yale training **after** OSS selection.

## Coverage and reproducibility

Added **23** attempts, **25** affiliations, **25** claims
(**15** high, **10** medium), and **3** organizations.
The database has **64** more claim/source links and **23**
more source entries; the coverage report counts **23** more
citations and **11** more distinct source documents. Revised **4** existing
affiliations and **10** claims. Re-import did not increase
the counts. SQLite integrity, foreign keys, and the automated
**200**-profile audit passed.

Box 715 dispositions: **10** temporal reviews, **6** primary
archival reviews, **4** identity reviews, **2** verified
employer/affiliation findings and **1** documented earlier
employer. Cumulative: **45,473** attempts, **17,283**
citations, **9,889** distinct source documents and **11,007**
primary archival reviews. All **23,978** printed rows are
linked. All **23,930** active profiles have a logged attempt,
a first source check and an archival assessment. **825**
(**3.4476%**) have a verified named employer and **2,255**
(**9.4233%**) a verified affiliation. An assessment is not
a completed research protocol. See [coverage](research_coverage.md).

## Public projection

The staged Pages-base build contains **26,319** HTML files:
**26,318** routes plus 404. Three organization routes were
added and none was lost. All **23,930** profiles match the
**26** public shards, the **11** former profile routes
work, and all internal links resolve. **55,992** external
URLs were inventoried, not all fetched. Static type checks
are clean. All **1,629** Python tests and **135** selected
browser checks passed, including **30** axe checks across
phone, tablet and desktop.

All **67** manifest assets match (**208,275,348** bytes).
The independent privacy scan found **0** unexpected identifier
matches in **26,391** artifacts. Staged manifest SHA-256:
`a5da6693d332731269f23632f2838c9f7c0119bbb6310d6ec5af5a10df61f44d`.
This batch is staged, not deployed; the [Batch 1445 release](release_batch_1445.md)
remains public.

## Replaying the batch

Apply on a private copy of the audited Batch 1450 checkpoint:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box715-closeout_batch-1451_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" audit-profiles --sample-size 200
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: [Box 716](../research/box716-opening_2026-12-06.md), **37**
filings; the next cumulative public release follows that review.
