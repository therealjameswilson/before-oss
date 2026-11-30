# Batch 1128 — page 218 opening checkpoint

Three first reviews are saved; counting the previously reviewed
Fisher Howe filing, **4 of 46** page 218 rows have a first review.
**42** remain. The name cells were checked against the rendered PDF.

- **Cecil de Blaquiere Howard (p. 218/7):** The index prints `Cecil De
  Blaqu`. The [National Academy register](https://nationalacademy.emuseum.com/internal/media/logodispatcher/Complete%20List%20of%20NAs.pdf)
  provides the full form. The [Brookgreen Gardens curator’s essay](https://tfaoi.org/aa/9aa/9aa361.htm)
  distinguishes American Red Cross relief work early in WWII from a
  different WWI Red Cross role, and dates his OSS attachment to 1943.
  The earlier affiliation is not labeled paid work or immediate.
- **Richard Hubbard Howland (p. 218/36):** The [Athens archives’ finding aid](https://www.ascsa.edu.gr/index.php/archives/richard-hubbard-howland-finding-aid)
  dates his Wellesley College art history work to **1939–1942**. The
  [Society of Architectural Historians memorial](https://sah.org/wp-content/uploads/2025/09/2007-vol-51-no-1-6.pdf)
  corroborates prewar teaching, the later OSS connection, and a
  separate Norton Fellowship in Athens, **1933–1936**. The fellowship
  is not classified as an employer. Wellesley is a verified earlier
  employer, not an asserted immediate predecessor.
- **Weston C. Howland Jr. (p. 218/37):** The private Army match agrees
  on distinctive name, Junior suffix and birth-year field; the Army
  name omits, rather than contradicts, the index middle initial. The
  [Woods Hole institutional memorial](https://www.whoi.edu/who-we-are/about-us/people/obituary/weston-dusty-howland-jr/)
  and [Vineyard Gazette obituary](https://vineyardgazette.com/obituaries/2009/05/14/dusty-howland-85-was-island-conservationist)
  document Milton Academy followed by Army service and OSS. The
  Army entry records July 16, 1943, not an OSS transfer day. No
  pre-OSS oil employment was established; the documented business
  career is postwar and other oil-related Howland names are not merged.

Local totals: **23,978/23,978** linked index rows, **23,933** active
people, **20,934** with saved attempts (**87.4692%**), **656** with a
verified named employer (**2.7410%**), **1,496** with a verified
affiliation (**6.2508%**) and **19,645** assessed for archival
follow-up (**82.0833%**). **2,999** people await a first review;
**11,329** require archival review. There are **10,212** citations
to **6,000** documents. Claim confidence: **2,096** confirmed,
**6,327** high, **3,995** medium, **531** low, **509** conflicting,
and **5** unresolved.

SQLite checks, the 200-profile audit and scratch public redaction
passed. An exact comparison against the Batch 1127 public projection
found only these three revised profiles, with no new or removed
entities. This checkpoint is local, not deployed.

Resume from private `batch1128-page218-opening.sqlite`; **14** other
Army candidates on p. 218 await adjudication. Replay from the page
217 closing checkpoint after checkpointing the official Army file:

```bash
python3 -m oss_research --db /absolute/path/to/working.sqlite import-reviewed-evidence research/evidence-page218-opening_batch-1128_2026-11-30.json
python3 -m oss_research --db /absolute/path/to/working.sqlite import-review-decisions research/army_review_decisions_2026-11-30_batch1128_page218_opening.csv
```
