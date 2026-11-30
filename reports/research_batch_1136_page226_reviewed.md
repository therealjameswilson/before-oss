# Batch 1136 — page 226 working checkpoint

This checkpoint has not been published. [Batch 1135](release_batch_1135.md)
is the independently verified live release.

- **George Iwatsubo:** The [contemporary resettler employment card](https://digicoll.lib.berkeley.edu/record/176513/files/cubanc_35_1_01277506ta_part_5.pdf#page=18)
  records seasonal farm work for F. Yoshida in Alamosa, Colorado,
  June–November 1943, and a shipping-clerk job for Stern McGivney & Co.
  starting December 8, 1943. The second job has no leaving date.
  The [1943 Canal High School yearbook](https://digicoll.lib.berkeley.edu/record/174579/files/cubanc_35_1_00260437ta.pdf#page=22)
  lists him among the seniors; school attendance is not employment.
  [Naoko Shibusawa's research](https://doi.org/10.1353/jaas.2005.0053)
  ties the same person to an August 1944 OSS hire and identifies
  his original OSS file. Neither job is labeled an immediate
  predecessor or last civilian employer before military service.
- **Sender Jaari:** The [1917–18 Sorø school annual](https://skolehistorie.dk/701876.pdf#page=52)
  lists him under his former name, Sender Jankelow. The
  [alumni memorial](https://slaegtsbibliotek.dk/2024/943276.pdf#page=17)
  identifies his 1922 school-leaving examination and reports that he
  worked mainly in business in Finland until about 1940. It names
  no employer or firm and does not establish the chronology of his
  U.S. intelligence appointments. A separate archival lead returned
  HTTP 403 and was not used as evidence.
- **Chito Isonaga:** The [opening review](research_batch_1136_page226_opening.md)
  documents earlier schooling in Japan without conflating later Army
  or CIA service with OSS service.
- **Army crosswalk:** Nine dated Army entries were checked against
  the printed rows and period codebook. Two observations predate OSS
  and six others carry an explicit timing qualification. One shared
  protected field remains in identity review and contributes no
  public occupation. The numbered Moe L Israel and Morris Israel
  entries have different fields and dates, and the unnumbered
  M. Larry Israel has not been linked to either. George Ivanco and
  George Ivankovic also remain separate.

Local counts: **23,978/23,978** source rows linked; **23,933** active
entities; **21,259 (88.8271%)** with saved attempts; **1,532 (6.4012%)**
with verified occupations or affiliations, including **666 (2.7828%)**
with verified named employers; **19,977 (83.4705%)** assessed for
archival follow-up, including **11,398** with that specific research
status. There are **10,421** source citation records in the research
database, representing **6,148** unique source documents. The test
export selected **8,604** public source entries. On page 226, **14/46** have an individual saved
attempt, up from two before the batch. This is first-attempt coverage,
not completion of every research protocol. **2,674** await a first
attempt across the index, including **32** on page 226.

Stored claims by confidence: 2,099 confirmed, 6,404 high, 4,027 medium,
531 low, 509 conflicting, and 5 unresolved. Queue statuses: 2 blocked
by source access, 309 candidate found, 337 completed, 548 conflicting
sources, 384 documented earlier employer, 1,234 in progress, 2,168
need identity review, 182 need timing review, 1,156 no reliable
result after protocol, 2,674 not started, 3,020 occupation only,
11,398 require archival review, and 521 verified employer found.
The coverage totals use claim eligibility, not just the queue label.

The checkpoint is backed up privately as `batch1136-page226-reviewed.sqlite`.
SQLite integrity and foreign-key checks, the **200-profile** audit, and
**591** Python tests passed. An isolated public export passed the
redaction and case-level checks, including employment versus education
and suppression of the shared-field occupation. To replay into a copy
of the Batch 1135 closing database:

```bash
(
  for stage in opening iwatsubo army jaari; do
    python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence \
      "research/evidence-page226-${stage}_batch-1136_2026-11-30.json" || exit
  done
  python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions \
    research/army_review_decisions_2026-11-30_batch1136_page226_army.csv
)
```

Resume on page 226 with the rows marked `not_started`. Keep leads
that lack an independent identity bridge out of the public claim data.
