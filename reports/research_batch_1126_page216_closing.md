# Batch 1126 — page 216 first-review closure

All **46** printed entries now have a saved first review. This snapshot
adds 43 first reviews after the [opening checkpoint](research_batch_1126_page216_opening.md).
The names and grade fields were checked against a rendered National
Archives page. A saved attempt is not exhaustive research or original
personnel-file inspection.

- **Samuel H. Horton:** The [FBI career summary](https://www.archives.gov/files/research/jfk/releases/2023/124-90092-10008.pdf)
  and [related office memorandum](https://www.archives.gov/files/research/jfk/releases/2023/124-90092-10007.pdf)
  identify Samuel Herman Horton and the transition to OSS. The former
  dates his FBI special-agent service to Jan. 15, 1940–Dec. 17, 1944
  and says he resigned to take the OSS position. This is an immediate
  federal assignment, not an inferred last private employer. The
  separate Herman and S. H. filings remain unresolved.
- **William J. Horrigan:** The [archival COI notes](https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full)
  record his duties assisting Commander Vanderbilt in the spring 1942
  service-command context. A July 1942 OSS memo summary and the later
  contributor profile help corroborate identity. The later reference
  to legal practice does not place it before OSS or name a firm.
- **William S. Hortos:** The [Greek Group VII roster](https://ossog.info/personnel.html)
  shows the indexed name and grade, and the [NPS history](https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm)
  identifies the 122nd Infantry Battalion as the teams' recruiting
  source. This is a qualified earlier military pathway; his individual
  transfer order was not found.
- **Army comparisons:** Twelve, including the opening Hopseker
  review, support dated civilian occupation categories with no named
  employer. Three remain provisional: Alfred A. Hormel Jr., Henry
  Hornblower II and Edward J. Hornyak. Initial or suffix discrepancies,
  the scope of the student-code documentation, and a postwar entry
  are recorded rather than used to fill gaps.
- **Withheld leads:** Ithaca directories support a pastorate for
  a Rev. Edward T. Horn, and an [AAS memorial](https://www.americanantiquarian.org/proceedings/44539367.pdf)
  documents graduate study for Henry Hornblower II. Neither is shared
  as a profile fact without the independent identity bridge. The
  memorial's postwar brokerage career is not assigned to pre-OSS years.

## Coverage

- **23,978/23,978** linked index rows; **23,934** active entities
  and **715** possible duplicate groups.
- **20,887 (87.2692%)** have a saved attempt; **3,047** still await
  first review. Page outcomes: one completed with direct transition
  evidence, 12 occupation-only, 22 identity review, three temporal
  review and eight archival review.
- **652 (2.7242%)** have a verified named employer; **1,488 (6.2171%)**
  have a verified affiliation. **19,603 (81.9044%)** have been
  assessed for archival follow-up; **11,320** specifically require it.
- **10,158** citation records across **5,957** unique documents;
  the [coverage ledger](research_coverage.md) gives confidence and
  status distributions.

Resume from private `batch1126-page216-closing.sqlite` with page 217
and the identity and original-file queues. Replay over the opening
checkpoint with:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page216-army_batch-1126_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1126_page216_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page216-closing_batch-1126_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
