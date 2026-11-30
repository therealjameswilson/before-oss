# Batch 1148 — page 238 opening checkpoint

The first reviewed profile on this page is Nathan H. Juran, row 18,
Box 386. His earliest identified studio was **RKO**, where the
[Los Angeles Times biography](https://www.latimes.com/archives/la-xpm-2002-nov-01-me-juran1-story.html)
and [Guardian biography](https://www.theguardian.com/news/2002/nov/11/guardianobituaries.filmnews)
describe him as an art-department draftsman. No particular RKO company
or employment date is inferred from the short studio label.

**Twentieth Century-Fox** is the most recent documented civilian
employer before his U.S. Navy service. The [AFI production record](https://catalog.afi.com/Film/26746-HOW-GREEN-WAS-MY-VALLEY)
and [Academy of Motion Picture Arts and Sciences](https://www.oscars.org/oscars/ceremonies/1942)
corroborate his 1941 art direction. Film credits do not determine his
first or last day on the payroll. The two obituaries report the Navy
and OSS sequence, and the [wartime patent application](https://patents.google.com/patent/US2410447A/en)
supports the exact initialed name and Navy affiliation by October 1944.
An immediate Navy pathway is shown as qualified; no dated transfer,
commissioning document or earlier naval unit has been identified.
The printed grade `Lt` is preserved, while commissioned status and
the branch interpretation of that abbreviation remain undetermined.

This adds **two high-confidence employer claims** for one person and
**one qualified military-affiliation claim**. Coverage from SQLite:

| Measure | Count | Coverage |
| --- | ---: | ---: |
| Printed index rows linked | 23,978 / 23,978 | 100% |
| Active profiles with a saved attempt | 21,745 / 23,933 | 90.8578% |
| Verified named employers | 672 / 23,933 | 2.8078% |
| Broader verified affiliations | 1,567 / 23,933 | 6.5474% |
| Assessed for archival follow-up | 20,474 / 23,933 | 85.5472% |

The schema, row membership, separate immediate and civilian claims,
repeat import, SQLite integrity and foreign keys passed. No Catalog API
calls were needed. This checkpoint is not reflected in the public
website.

Resume from the private `batch1148-page238-opening.sqlite` backup,
or replay into a copy of the [Batch 1147 closure](research_batch_1147_page237_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-nathan-h-juran_batch-1148_2026-11-30.json
```

**45** profiles on printed p. 238 and **2,188** overall await a first
review. Check publishing and emigration records for Kurt Juhn without
identifying the writer with the indexed name until a dated bridge is
found. Keep the differently initialed Judels records and the two
printed Jurisic variants separate pending corroboration.
