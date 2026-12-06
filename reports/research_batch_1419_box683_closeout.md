# Batch 1419: Box 683 documentary review

Visually checked all **24** Box 683 filings in
[printed p. 412, rows 19–42](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=412).
All print the location `230/86/40/02` and no notes. Row 29 prints
`B` in the first-name column and `P` in the middle-initial column;
neither is expanded. No printed fields or source-to-profile links
were corrected, consolidated, or deleted.

## Evidence and decisions

- **Arthur M. Schlesinger Jr.** In
  [his own account](https://znaci.org/00001/294.pdf#page=70),
  Schlesinger dates his departure from OWI to **April 1943** and
  his OSS appointment to **May 1943**. The existing immediate
  affiliation keeps its stable ID and now specifies the Domestic
  Branch Writers Bureau. The account retrospectively uses the OWI
  name for his early-1942 Washington start; [James Chace's
  review](https://www.nybooks.com/articles/2000/12/21/the-age-of-schlesinger/)
  identifies the job at the Office of Facts and Figures, and
  [RG 208's administrative history](https://www.archives.gov/research/guide-fed-records/groups/208.html#208.1)
  dates the consolidation to June. This is recorded as a distinct
  earlier government role without inventing a personal transfer date.
  Do not use the Pringle papers guide's July date for Schlesinger's
  individual resignation. The [1938 award notice](https://www.thecrimson.com/article/1938/2/14/four-harvard-men-are-recipients-of/)
  and [Harvard's biographical account](https://news.harvard.edu/gazette/story/2007/03/arthur-schlesinger-jr-dies-at-89/)
  separately support 1938–39 study at Peterhouse as a Henry Fellow.
  Neither that fellow status nor his Harvard Society of Fellows
  membership is treated as a university job. A March 1945 Army
  card does not identify the 1943 OSS starting point.
- **Robert Schlangen.** The [National Park Service history](https://www.nps.gov/parkhistory/online_books/oss/chap7.pdf#page=21)
  names the State Department as the organization from which he came
  to a June 1942 training class. It does not state his department
  title or payroll date. The intake candidate from the same literal
  name is not assigned to this unnumbered filing.
- **Protected Army comparisons.** Twelve nonshared full-field
  comparisons returned ten literal agreements and two differences.
  Louis A. Schlafani and Louis A. Sclafani share the unique complete
  field and given name plus initial; the printed spelling stays.
  Peter F. Schinchirimini's field selects a materially different
  name; those facts are withheld and the conflict remains open.
  Of the ten attributable intake records recorded in this batch,
  the Hollis R. Schilt and James C. Schindler records are reserve
  entries, not active-duty start dates. Seven
  [occupational categories](https://catalog.archives.gov/id/1263923)
  were checked against the historical codebook. They are qualified
  observations, not exact jobs, named employers, or final civilian
  positions. Neither the Schimpf group heading nor the nonspecific
  Schilt and Schimmel fields are published as occupations.
- **Open identification.** Only the numbered Robert M. Schiff
  filing has the protected bridge to the literal candidate. The two
  profiles remain separately linked. B. P. and Peter F.
  Schinchirimini lack a reliable link, as do Frederick C. Schlein
  and the separately filed Frederick C. Schlien. The
  [NYPL wartime correspondence guide](https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=120)
  gives Edmond Robert Schlesinger as a candidate but does not prove
  the Box 683 identity. The speculative alias `Edmund Schlesinger`
  is removed from searchable variants. No publisher or newspaper
  is assigned.

## Coverage and validation

Added **24** attempts, **19** affiliations, **19** claims and
**17** citation records; revised the existing OWI affiliation and
claim. Box outcomes: **7** primary archival-review statuses,
**4** identity reviews, **8** temporal reviews, **2** occupation-only
reports, **1** conflict, **1** completed outcome and **1** existing
verified-employer status.

All **23,978** source rows are linked to **23,930** active profiles.
All active profiles have a logged research attempt, source inspection,
and archival-review assessment. These counts do not show that each
person's prehistory has been established. The checkpoint records
**44,661** attempts, **16,512** citations and **9,592** unique
source documents. **819** people have a verified named employer
(**3.4225%**) and **2,205** have a verified affiliation (**9.2144%**).
**11,515** have primary archival-review status. See
[the exact status and claim-confidence breakdown](research_coverage.md).

SQLite integrity, foreign keys and the 200-profile automated audit
passed. Comparison against Batch 1418 found no change to parsed
or printed index fields and no change to source-to-profile membership.
The changed fields are research evidence and manual-review metadata.
The same bundle imported twice without duplicating historical records.

The staged `/before-oss` build produced **26,261** HTML routes.
All previous routes remain, including **23,930** direct profiles in
**26** shards and **11** former profile redirects. Peterhouse is
the new organization route. Internal links resolve; **55,751** external
targets were inventoried, not all fetched. All **67** manifest assets
matched (**202,373,408** bytes); manifest SHA-256:
`506e99167c2abc7945a46a8176dcd0521b0a995fda60ce83dc3256200f15ae17`.
The protected-identifier audit found no unexpected matches in
**26,333** public artifacts. This is staged validation; the live
Pages manifest still matches [Batch 1417](release_batch_1417.md).

The Python suite ran **1,494** tests with one checkpoint-dependent
skip; that test passed separately against the populated checkpoint.
All **78** staged desktop, phone and tablet browser tests passed:
**9** Box 683 cases, **33** core cases, **6** analysis cases and
**30** axe accessibility cases.

To replay on a private copy of the Batch 1418 database:

```sh
python3 -m oss_research --db "$NEXT_CHECKPOINT" import-reviewed-evidence \
  research/evidence-box683-closeout_batch-1419_2026-12-06.json
python3 -m oss_research --db "$NEXT_CHECKPOINT" coverage-report
```

Next: **Box 684**, **31** filings on p. 412 rows **43–46**
and p. 413 rows **1–27**. See the [opening inspection](../research/box684-opening_2026-12-06.md).
