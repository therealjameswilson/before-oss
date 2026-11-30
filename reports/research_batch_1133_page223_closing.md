# Batch 1133 — page 223 first-review closure

All **46** printed rows now have a saved individual outcome: **45**
new first reviews since the last release and one existing archival
review outcome. On this page, **25** need identity review, **8** need
timing review, **5** have occupation-only evidence, **7** require an
archival review, and **1** has a documented conflict. No physical file
was opened; a first review is not a complete research protocol.

- **Chiyoki Ikeda:** The [CIA chronology](https://www.cia.gov/legacy/honoring-heroes/heroes/chiyoki-ikeda)
  identifies the U.S. Army as the immediate affiliation. The 442nd
  Regimental Combat Team is an earlier assignment; engineering studies
  at the University of Hawaii are not employment. The [veterans
  association's merged roster](https://java-us.org/wp-content/uploads/2023/09/7.pdf)
  matches the protected field, replacing an unavailable older link.
- **Aldo Icardi:** The [declassified memorandum](https://www.cia.gov/readingroom/docs/CIA-RDP62-00631R000200030050-3.pdf)
  places legal study in Pittsburgh before military service.
  [Contemporary reporting](https://time.com/archive/6617540/armed-forces-the-case-of-the-missing-major/)
  names the University of Pittsburgh and dates degree completion
  after the war. No prewar law practice or employer is inferred.
- **Army observations:** The protected field verified nine matches
  against the pinned 9,200,232-record Army file, including civil
  occupation codes read against the rendered contemporary codebook.
  Five public observations name no employer. Harry V. Hyder Jr.'s
  stenography/typing category is visibly qualified because the exact
  sequence relative to OSS is unresolved. The four 1943 observations
  remain in review, pending each person's OSS chronology. No exact
  surviving comparison was found for either of the two padded
  seven-digit fields; no officer or malformed field was silently repaired.
- **Peter Hyun Jr.:** [University of Hawaiʻi Press](https://uhpress.hawaii.edu/title/in-the-new-world-the-making-of-a-korean-american/)
  documents a Peter Hyun's prewar theatre work, but the military roster
  uses a different protected field and does not record the junior
  suffix. Keep the observed disagreement visible without attaching
  the career or implying that the discrepancy proves two people.
- **Huyck and Imazeki:** The two Lillian Huyck filings remain separate
  in their existing possible-duplicate group. Wartime newspaper and
  federal-agency leads for Howard M. Imazeki do not establish the OSS
  start or the order of prior roles. The Imazu and Idland leads are
  retained in the [opening review](research_batch_1133_page223_opening.md)
  but not published as established employer claims.

## Coverage

- **23,978/23,978** index rows linked to **23,933** active entities.
  **716** possible duplicate groups and **633** recorded conflicts.
- **21,157/23,933 (88.4010%)** have a saved attempt; **2,776** await a
  first review. **665 (2.7786%)** people have a verified named employer.
  The broader confidence-qualified measure, including occupation-only
  evidence, covers **1,519 (6.3469%)**.
- **19,881 (83.0694%)** assessed for archival follow-up; **11,377**
  specifically require it. **10,369** citations across **6,114**
  distinct documents. Full status and confidence counts are in the
  [coverage report](research_coverage.md).

Resume from the private `batch1133-page223-closing.sqlite`; to replay
from a copy of the Batch 1132 release database:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page223-opening_batch-1133_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page223-army_batch-1133_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1133_page223_army.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page223-closing_batch-1133_2026-11-30.json
```
