# Batch 1188: page 278 working checkpoint

This unpublished checkpoint records **19 first reviews**, **1
follow-up**, and **10 cited claims**: **5 high** and **5 medium**.
On [page 278](https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf#page=278),
all **46** printed originals are preserved. **26** profiles still
await a first review; the earlier Franklin A. Lindsay outcome remains
unchanged.

- Of **22** original eight-digit fields compared, **18** returned
  candidates. **Nine** were accepted and **nine** held. The remaining
  four exact and two cautiously padded comparisons were negative.
  That is a bounded Army comparison, not an absence of wartime service.
- Four of the nine occupational or student categories are dated
  after OSS was created and remain qualified. Earlier categories
  identify work such as industrial engineering, stenography or
  typing, and wholesale management, but no employer. The combined
  filling-station/parking-lot classification does not establish work
  for an oil company.
- **Pertti J. C. Lindfors:** the
  [Finlandia Foundation account](https://finlandiafoundation.org/wp-content/uploads/2023/06/FFN-SPRING-2023-FINNISH-LINE_pdf.pdf#page=20)
  places Berkeley study before wartime service. A December 1942
  student-coded Reserve candidate aligns with the field on the
  ungraded original only. The Berkeley claim is qualified and remains
  student status. The separately filed second lieutenant receives no
  school or service history, and neither filing is merged or renamed.

Working totals: **23,393/23,933 (97.7437%)** with a recorded attempt,
**730 (3.0502%)** with a verified named employer, **1,775 (7.4165%)**
with a verified affiliation, and **22,163 (92.6044%)** assessed
for archival follow-up. **540** profiles await a first review. SQLite
integrity, foreign keys, and the checkpoint regression tests passed.

Resume from private `research/backups/batch1188-page278-opening.sqlite`.
To replay on a copy of the page 277 final database with the project’s
existing Army candidate comparisons:

```sh
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page278-army_batch-1188_2026-12-01.json
python3 -m oss_research --db CHECKPOINT import-review-decisions research/army_review_decisions_2026-12-01_batch1188_page278_army.csv
python3 -m oss_research --db CHECKPOINT import-reviewed-evidence research/evidence-page278-lindfors_batch-1188_2026-12-01.json
```

Continue with the remaining page 278 first reviews, preserving the
separate William Lindblad and Frank/Franklin Lindsay originals.
