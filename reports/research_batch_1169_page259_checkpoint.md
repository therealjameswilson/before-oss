# Batch 1169: page 259 working checkpoint

**15** first-source reviews and **one** follow-up add **16** claims.
Sixteen of the **46** original rows on page 259 now have reviewed profiles,
including the existing review of Leonard Krieger. **30** remaining rows
on this page still need a first review. The latest public site reflects
the separately verified page 258 release.

- **James Speyer Kronthal:** the [CIA personal-history summary](https://www.cia.gov/readingroom/docs/OS%20-%20KRONTHAL%2C%20JAMES%20SPEY%5B15771687%5D.pdf#page=7)
  documents **Speyer & Co.** as his named banking employer from October 1934
  to 1938. It describes subsequent art-history teaching at Harvard and
  Radcliffe but does not specify terms or payroll. The [government employment
  summary](https://www.cia.gov/readingroom/docs/OS%20-%20JAMES%20SPEYER%20KRONTHA%5B15780977%5D.pdf#page=1)
  groups COI/OSS dates starting in April 1942. The [National Archives agency
  chronology](https://text-message.blogs.archives.gov/2021/08/24/the-creation-of-the-office-of-strategic-services-oss/)
  means the April start cannot be his OSS appointment date. COI remains a
  qualified immediate predecessor, not a new verified civilian employer.
- **Alexander S. Krivokapich:** the contemporary [OSS board record](https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=57)
  identifies earlier civilian work as an architect and a coffee plant operator,
  but names neither employer. The board records an OSS assignment preceding
  the independently corroborated Army entry. Both dates in the board record
  are retained and the conflict is excluded from immediate-affiliation totals.
- **Army comparisons:** all **14** exact-field hits were reviewed after scanning
  **9,200,232** pinned Army records. Nine document an occupation or student
  category without a named employer. Four are material name conflicts and
  transfer no dates or occupations. One is contextual to Krivokapich’s prior
  review without adding a work category. Adjacent Kruckosky filings remain
  separate; both uninitialized Elizabeth Krishna rows are still in the queue.

The unpublished checkpoint has **23,978** linked original rows, **22,619 /
23,933 (94.5097%)** profiles with documented attempts, **711** verified named
employers, **1,698** verified affiliations, and **21,382** assessed for archival
follow-up. **1,314** profiles await first review. Claims are **2,105** confirmed,
**6,700** high, **4,350** medium, **535** low, **513** conflicting and **5**
unresolved; **11,457** citation links and **6,861** unique source documents.

## Resume

Use the private `research/backups/batch1169-page259-reviewed-army.sqlite` in
the active research workspace. To replay the checkpoint from the page 258
closeout, apply these imports in order:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page259-opening_batch-1169_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page259-army_batch-1169_2026-11-30.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-11-30_batch1169_page259_army.csv
```

Continue on the 30 outstanding rows. A postwar memorial for an Elizabeth
Krishna born too late for wartime service does not identify either original row.
