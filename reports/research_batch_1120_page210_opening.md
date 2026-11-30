# Batch 1120 — page 210 opening checkpoint

- **Birger I. Hjelvik:** the nonshared protected Army comparison
  agrees with the original p. 210/1 listing and a published roster
  using **Berger I. Hjelvik**. His Army entry of September 9, 1942,
  records the civilian category for unskilled lumbering, rafting,
  or woodcutting. This supplies a dated occupation category, not
  a named employer or the date of his first OSS appointment.
- **Victor F. Hockmeyer:** [Lowell's industrial history](https://lowelllandtrust.org/wp-content/uploads/2016/11/Changing_Course_A_History_of_River_Meadow_Brook_Final.pdf)
  places Victor at Hockmeyer Brothers, Inc. in its account of
  the 1936 mill purchase. The [1946 business directory](https://ldsgenealogy.com/MA/books/Lowell-MA-City-Directory-1946-part-48.htm)
  identifies the same firm and full initialed name, but does not
  justify assigning him a pre-OSS presidency. The [CIA case log](https://www.cia.gov/readingroom/docs/FOIA%20CASE%20LOG%20CALENDER%20YE%5B16111550%5D.pdf)
  expands the name to Victor Fuller Hockmeyer; it records a
  request, not personnel-file findings. His exact earlier title
  and last civilian employer remain open questions.

Page 210's original printed names were visually checked. The
Army comparison revalidated **9,200,232** bulk records and
**10** already checkpointed leads, of which **8** agree on
name and **2** do not. Only Hjelvik's result was accepted in
this stage; **9** remain to review. Myron A. Hofer and Myron
Arms Hofer remain separately filed.

Working totals: **23,978/23,978** linked rows; **20,574/23,934
(85.9614%)** people with saved attempts; **645 (2.6949%)**
with verified named employers; **1,471 (6.1461%)** with verified
affiliations; **19,320 (80.7220%)** assessed for archival follow-up.
**3,360** people still await a first review, including **44**
on page 210. There are **9,961** claim-linked citations across
**5,827** source documents.

The private `batch1120-page210-opening.sqlite` checkpoint is not
part of the Batch 1119 public release. To replay onto that release's
working database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-birger-hjelvik_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1120_page210_hjelvik.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page210-victor-hockmeyer_batch-1120_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
