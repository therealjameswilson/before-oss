# Batch 1138 — page 228 first-review closure

All **46** printed entries now have individual first reviews; **44** were
added since the prior public release. The page has **20** identity holds,
**2** timing holds, **12** occupation-only outcomes, **8** requiring
archival review, **2** conflicts, **1** documented earlier employer
outcome and **1** previously verified employer outcome. First reviews
are not completed protocols or examinations of the personnel files.

- **Lloyd V. Jacquet:** The [opening review](research_batch_1138_page228_opening.md)
  documents three earlier employers from dated trade notices: the
  New York Evening Mail, Westinghouse Electric and National Carbon
  Company. It does not identify his immediate OSS predecessor.
- **Theodore Ridgway Jaeckel:** The [Princeton class memorial](https://www.princeton.edu/~paw/archive_new/PAW02-03/06-1204/memorials.html)
  documents a 1938 graduation and publishing work before OSS without
  naming the employer. It puts the two named publishing jobs after his
  1971 Foreign Service retirement; neither is counted as earlier work.
- **Nithipatana Jalichandra:** The Thai student-volunteer roster and
  [dated photograph caption](https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf#page=7)
  support the student's identity and path to the Free Thai. Neither
  identifies his school, any employer, or the exact relationship and
  sequence between his Free Thai and OSS records.
- **Army comparisons:** **17/22** unmodified fields produced leads;
  none of **3** optional padded comparisons matched. Eleven civilian
  categories, including Ballard Jamieson's photography and George
  Jamison Jr.'s student status, are independently cited but qualified
  for timing. No code names a workplace. Two conflicting names, two
  probable identities, one uninformative category and one 1946
  observation did not become published roles.
- **Held leads:** Tracy Jaeckel's fencing and legal leads and Edwin C.
  Jahn's forestry research need a direct wartime identity bridge.
  Robert Jaffe and Robert Jaffee remain two different profiles, not
  one combined biography.

## Coverage

- **23,978/23,978** indexed rows linked to **23,933** active entities;
  **716** possible duplicate groups and **636** recorded conflicts.
- **21,381/23,933 (89.3369%)** have saved research attempts, including
  those awaiting review; **2,552** await a first attempt. **667
  (2.7869%)** have verified named employers and **1,537 (6.4221%)**
  have broader verified affiliation evidence.
- **20,090 (83.9427%)** assessed for archival follow-up; **11,420**
  explicitly require it. The database has **10,482** citation
  records, representing **6,192** unique source documents. The
  public release selects **8,630** source entries. See [all status
  and confidence counts](research_coverage.md).

The private checkpoint is `batch1138-page228-closing.sqlite`.
To replay into a copy of the [page 228 opening database](research_batch_1138_page228_opening.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page228-army_batch-1138_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1138_page228_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page228-closing_batch-1138_2026-11-30.json
```

Continue with printed page 229 from this checkpoint. First review and
archival assessment count separately from completion and verified work.
