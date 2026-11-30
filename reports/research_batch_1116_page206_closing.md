# Batch 1116 — page 206 first-review closure

All **46** printed rows on page 206 are still linked to **46** distinct
profiles and now have saved first reviews: two in the
[opening checkpoint](research_batch_1116_page206_opening.md), 20 in the
[Army and career checkpoint](research_batch_1116_page206_army_careers.md),
and the 24 in this closing checkpoint. First review does not establish
every earlier career or complete outstanding historical or archival work.

- **Hamilton Heyl** worked in the Mail Room and Duplicating at NBC in
  1939. His Army clerk code three years later does not name an employer.
- **Henry K. Heuser** is linked to earlier appointments at Minnesota and
  Fletcher. Harvard teaching is an academic affiliation in the absence
  of appointment terms. The separately indexed Heinrich K. Heuser has
  not been merged.
- **Earle B. Hiatt** is listed in the [official Army bulk
  file](https://catalog.archives.gov/id/1263923) on April 10, 1940. The
  full name and middle initial agree, and a single leading padding zero
  accounts for the differing presentation of a nonshared private field.
  The 1940 occupational code, grade and unit are not interpreted.
- **Arthur D. Hickerson** appears as a second lieutenant in the
  [17th Airborne Division order](https://worldwartwoveterans.org/wp-content/uploads/2024/10/17th-Airborne-Division-General-Orders-Part-2-of-3.pdf)
  for March 24, 1945 (order No. 30, issued May 8, physical PDF p. 43).
  The full name and protected field agree in the [Fifteenth Army
  promotion order](https://www.indianamilitary.org/106ID/AllRef/074.pdf)
  of May 16. The March assignment cannot yet be placed in relation to
  his OSS service. An independently discovered enlisted Army row with
  the same name is not assigned to him.
- **Withheld candidates:** official Army histories describe John Hessel's
  civilian engineering and later uniformed service, but do not tie
  the engineer to the indexed field. An independent research profile
  for an Abraham Hewitt who became a soldier in 1942 is similarly not
  linked; his trust-company employer is not assigned to the OSS filing.
  The Army-file name sweep finds ten Henry Hesses and twelve John R.
  Hickses, none of them linked to the respective files. Absence of an
  Army match does not rule out military or civilian service.

## Coverage after closure

- **23,978 / 23,978** linked source rows; **23,934** active person
  entities and **715** possible duplicate groups.
- **20,436 / 23,934 (85.3848%)** have a saved research attempt.
  **3,498** await their first review. The current sequence continues on
  page 207, with earlier gaps still in the queue.
- **639 (2.6698%)** have verified named employers; **1,454 (6.0750%)**
  have verified affiliations under the stricter aggregate rules, which
  exclude unsequenced wartime evidence.
- **19,200 (80.2206%)** assessed for archival follow-up. **11,154**
  currently have `requires_archival_review` as their research status.
  Assessment is not inspection of the original file.
- **9,838** claim-level citations across **5,741** source documents.
  Named employment claims in SQLite: **76 confirmed**, **770 high**,
  **282 medium**, **2 low**, **1 conflicting**, **0 unresolved**. See
  [the coverage report](research_coverage.md) for all research statuses.

Resume from the private `batch1116-page206-closing.sqlite` backup.
To replay the last 24 reviews after the earlier page 206 checkpoints:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page206-closing_batch-1116_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
