# Batch 1554: Box 817 documentary review

Reviewed **28** printed filings at **230/86/42/07**,
p. 491 rows **3–30**. The protected comparison
found **6** name agreements and **3** misses.
Thirteen filings had separate literal name leads.
No searches were capped; no people or rows were merged.

- **Eugene P Warner.** The [May 1944 board transcript](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full)
  records his January 1942 COI appointment and
  earlier reporting and writing without a named
  employer. The June departure, Red Cross work and
  later OSS duty prevent treating the whole period as
  an uninterrupted COI-to-OSS transfer.
- **John S Warner.** The [career account published in
  his obituary](https://www.legacy.com/us/obituaries/washingtonpost/name/john-warner-obituary?id=5562689)
  dates Union Trust Company work through March 1943,
  when he entered active duty. He had enlisted as an
  aviation cadet the previous July. His 390th
  Bombardment Group duty was the last documented
  operational assignment, not a proven direct transfer
  from that unit. The end date is left open.
- **Sam Bass Warner.** The [Copyright Office biography](https://www.copyright.gov/about/registers/warner/warner.html),
  [Oregon register](https://scholarsbank.uoregon.edu/server/api/core/bitstreams/94497124-59ec-4168-b129-ec55e23a84c2/content#page=10)
  and [1929 Harvard account](https://www.thecrimson.com/article/1929/9/25/distinguished-jurists-attend-dedication-of-langdell/)
  support separate Oregon, Syracuse and Harvard Law
  teaching appointments. Harvard Law School is his
  last documented civilian employer. The War
  Production Board role is documented separately;
  evidence does not fix its relationship to OSS.
- **W. Lloyd Warner.** A [Notre Dame faculty notice](https://archives.nd.edu/pr/pdf/PR_1958_07.pdf#page=9)
  and the [Australian science biography](https://www.eoas.info/biogs/P002717b.htm)
  support Harvard teaching before his Chicago
  appointment. The business school post overlaps the
  anthropology appointment. Neither this chronology
  nor [Chicago's archive](https://photoarchive.lib.uchicago.edu/db.xqy?one=apf1-08578.xml)
  establishes an immediate pre-OSS predecessor.
- **Northam Warren Jr.** The [Princeton memorial](https://paw.princeton.edu/memorial/northam-warren-jr-37)
  distinguishes the younger Warren. An [industry history](https://www.cosmeticsandskin.com/companies/northam-warren.php)
  puts him at Northam Warren Corporation around its
  1940 Stamford move. The [industrial inventory](https://connecticutmills.org/find/details/northam-warren-corp)
  corroborates the plant, not his appointment. Publish
  only a qualified earlier job, not a verified last
  employer or a postwar employer projected backward.

Outcomes: **2** verified-employer statuses, **1**
earlier-employer status, **1** completed prior
affiliation review, **6** occupation-only findings,
**10** needing identity review and **8** chiefly archival.

## Verification and continuation

The corrected bundle reproduced byte for byte.
Repeated import and independent replay agreed
with the export input across **10** stable tables;
the six outside-box checks passed. **1,820**
Python tests and the **200-profile** structural audit
passed. All **67** staged manifest assets matched,
and **69** public artifacts had zero unexpected
protected identifier matches.

[Coverage](research_coverage.md): **23,978** linked
printed rows, **23,930** active profiles with documented
source inspections, **48,279** attempts, **847**
verified-employer profiles (**3.5395%**), **2,380**
verified-affiliation profiles (**9.9457%**) and
**10,031** chiefly archival profiles. All **23,930**
profiles were assessed for archival need, not physically
examined. **19,403** citations lead to **10,783**
unique source documents.

Claims attached to named employment or self-employment:
**117** confirmed, **1,236** high, **441** medium,
**16** low, **8** conflicting and **2** unresolved.
Counts include all publication statuses.

Resume from `research/backups/batch1554-box817-audited.sqlite`.
SHA-256: `fe76e10136f03a457ab3485da17633516f1b433a106d658d73fc83516510184c`.
Next: [Box 818](../research/box818-opening_2026-12-07.md).

```sh
python3 -m oss_research --db PATH_TO_PRIOR_CHECKPOINT_COPY import-reviewed-evidence \
  research/evidence-box817-closeout_batch-1554_2026-12-07.json
```
