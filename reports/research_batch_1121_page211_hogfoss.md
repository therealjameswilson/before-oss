# Batch 1121 — page 211 opening checkpoint

**Adolph Hogfoss (printed p. 211/38; Box 340).** The North Dakota
[official Veterans Affairs roster](https://www.veterans.nd.gov/sites/www/files/documents/resource/H.pdf#page=114)
agrees with the name and private index field independently of the
Army extract. It records service from April 23 to October 8,
1941, and a new entry in January 1943. The [CIA-held 1975 press
translation](https://www.cia.gov/readingroom/docs/CIA-RDP79M00467A000200100009-0.pdf)
corroborates later OSS service, but it does not name his last
pre-OSS Army unit or supply an individual first OSS appointment date.

The 1941 Army entry and official code list together document a
civilian category for secondary-school teachers and principals.
This does not identify a school, job title or employer. The
[1954 local-history item](https://pctribune.com/wp-content/uploads/2024/05/Pope-County-Tribune-Eedition-5-20-24.pdf)
is an explicitly later seed-business role. The earlier Army service
and civilian category are saved separately.

All **23,978** source rows remain linked. Working coverage is
**20,619/23,934 (86.1494%)** with a saved attempt;
**647 (2.7033%)** have a verified named employer;
**1,475 (6.1628%)** have a verified affiliation; and
**19,363 (80.9016%)** have been assessed for archival follow-up.
**3,315** people await a first review, including **45** on
page 211. This profile is not included in release 1120.

Resume from the private `batch1121-page211-hogfoss.sqlite` checkpoint,
or replay onto the [Batch 1120 closure](research_batch_1120_page210_closing.md):

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page211-adolph-hogfoss_batch-1121_2026-11-29.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-29_batch1121_page211_hogfoss.csv
python3 -m oss_research --db /absolute/path/to/working.sqlite coverage-report
```
