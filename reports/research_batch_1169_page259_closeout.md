# Batch 1169: page 259 closeout

All **46** entries printed on [page 259](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=259)
link to person profiles with documented reviews. This batch added **45**
first reviews, one follow-up and **31** new cited claims. Both original
Elizabeth Krishna rows are listed separately as possible duplicates; the
available evidence does not justify merging them. The driving occupation
indexed in Army records for Francis J. Kruckosky is not applied to the
separate Francis S. Kruckosky row.

## What the sources establish

- **Evelyn Charlotte Kritini:** Her [biography](https://www.legacy.com/us/obituaries/washingtonpost/name/evelyn-offutt-obituary?id=6100506)
  specifically puts **War Department** research work before the OSS. Earlier
  Hartford work is documented but unnamed. The [War Refugee Board finding
  aid](https://www.fdrlibrary.org/documents/356632/390886/findingaid_warrefugeeboard.pdf/1262ee25-a36c-4bd9-a6ed-093b2dc82157#page=40)
  lists a personnel application under her full name; it corroborates identity
  but does not make the War Refugee Board an employer. Her earlier studies
  are labeled as schooling.
- **John Krimsky:** [Billboard’s June 1937 report](https://www.worldradiohistory.com/Archive-All-Music/Billboard/30s/1937/Billboard-1937-06-12.pdf#page=48)
  describes responsibility for entertainment and special events at the **New
  York World’s Fair**, corroborated by the [NYPL corporation records](https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/nywf39fa.pdf#page=173)
  and the [American Jewish Archives biography](https://www.americanjewisharchives.org/wp-content/uploads/concise-dictionary-of-american-jewish-biography-complete.pdf#page=345).
  An earlier production credit is a separate affiliation, not a payroll claim.
- **James Speyer Kronthal:** [CIA personnel-history summaries](https://www.cia.gov/readingroom/docs/OS%20-%20KRONTHAL%2C%20JAMES%20SPEY%5B15771687%5D.pdf#page=7)
  identify **Speyer & Co.** as the earlier banking employer. Harvard and
  Radcliffe teaching are separate institutional affiliations, and the combined
  COI/OSS entry does not justify assigning April 1942 as a personal OSS start.
- **Alexander Krivokapich:** The [OSS wartime board](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=57)
  records architecture and coffee-plant work but names neither employer.
  Its internally inconsistent Army and OSS dates remain visible, without
  choosing a corrected date or counting a disputed immediate assignment.
- **Other evidence:** Harrison Krider’s scoutmaster role is volunteer service.
  Seymour Krieger’s dated FCC and earlier Antitrust Division roles remain
  qualified until an independent source bridges the uninitialized OSS filing.
  A draft-era educational account and contemporary campus sources substantiate
  student leads without identifying employers.

## Recorded coverage

| Measure | Count |
| --- | ---: |
| Linked original rows | 23,978 / 23,978 |
| Active person profiles | 23,933 |
| Profiles with a documented attempt | 22,649 (94.6350%) |
| Verified named-employer profiles | 713 (2.9792%) |
| Verified-affiliation profiles | 1,701 (7.1073%) |
| Assessed for archival follow-up | 21,409 (89.4539%) |
| Profiles awaiting a first review | 1,284 |
| Profiles with research status requiring archival review | 11,695 |
| Claim citations / unique source documents | 11,486 / 6,886 |

The [coverage report](research_coverage.md) records **2,105** confirmed,
**6,708** high, **4,357** medium, **535** low, **513** conflicting and **5**
unresolved claims, plus the research status counts. An archival assessment
does not mean a physical folder was reviewed.

## Resume

Use the private `research/backups/batch1169-page259-closed.sqlite` in the
active workspace. To replay from the [intermediate checkpoint](research_batch_1169_page259_checkpoint.md):

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page259-documentary_batch-1169_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page259-closeout_batch-1169_2026-11-30.json
```

Continue with the original rows on p. 260 and the page 259 archival referrals.
